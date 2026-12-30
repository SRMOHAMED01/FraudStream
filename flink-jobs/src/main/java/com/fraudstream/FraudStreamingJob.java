package com.fraudstream;

import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fraudstream.rules.RuleSet;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.DateTimeException;
import java.util.Map;
import org.apache.flink.api.common.eventtime.WatermarkStrategy;
import org.apache.flink.api.common.typeinfo.TypeInformation;
import org.apache.flink.api.java.tuple.Tuple2;
import org.apache.flink.api.java.tuple.Tuple4;
import org.apache.flink.api.common.typeinfo.Types;
import org.apache.flink.api.java.utils.ParameterTool;
import org.apache.flink.connector.base.DeliveryGuarantee;
import org.apache.flink.connector.kafka.sink.KafkaRecordSerializationSchema;
import org.apache.flink.connector.kafka.sink.KafkaSink;
import org.apache.flink.connector.kafka.source.KafkaSource;
import org.apache.flink.connector.kafka.source.enumerator.initializer.OffsetsInitializer;
import org.apache.flink.connector.kafka.source.reader.deserializer.KafkaRecordDeserializationSchema;
import org.apache.flink.streaming.api.datastream.DataStream;
import org.apache.flink.streaming.api.datastream.SingleOutputStreamOperator;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;
import org.apache.flink.streaming.api.functions.ProcessFunction;
import org.apache.flink.util.Collector;
import org.apache.kafka.clients.consumer.ConsumerRecord;

public final class FraudStreamingJob {
    private static final String TOPIC = "fraud.transactions.";

    public static void main(String[] args) throws Exception {
        ParameterTool parameters = ParameterTool.fromArgs(args);
        String brokers = parameters.get("brokers", "kafka:9092");
        String rulesPath = parameters.get("rules", "/opt/fraudstream/rules-v1.json");
        RuleSet rules = RuleSet.load(rulesPath);
        StreamExecutionEnvironment environment = StreamExecutionEnvironment.getExecutionEnvironment();
        environment.setParallelism(parameters.getInt("parallelism", 1));
        environment.enableCheckpointing(10_000L);
        environment.getCheckpointConfig().setCheckpointStorage(
            parameters.get("checkpoint-uri", "file:///tmp/flink-checkpoints"));
        KafkaSource<Tuple4<String, Integer, Long, byte[]>> source = KafkaSource
            .<Tuple4<String, Integer, Long, byte[]>>builder()
            .setBootstrapServers(brokers)
            .setTopics(TOPIC + "raw.v1")
            .setGroupId("fraudstream-scoring-v1")
            .setStartingOffsets(OffsetsInitializer.earliest())
            .setDeserializer(new RawDeserializer())
            .build();

        SingleOutputStreamOperator<Tuple2<Long, String>> validated = environment
            .fromSource(source, WatermarkStrategy.noWatermarks(), "Raw transactions").uid("raw-transactions")
            .process(new Validate()).name("Validate transaction").uid("validate-transaction");
        WatermarkStrategy<Tuple2<Long, String>> eventTime = WatermarkStrategy
            .<Tuple2<Long, String>>forBoundedOutOfOrderness(Duration.ofSeconds(rules.outOfOrderSeconds()))
            .withTimestampAssigner((event, previous) -> event.f0)
            .withIdleness(Duration.ofSeconds(rules.idleSeconds()));
        SingleOutputStreamOperator<String> scored = validated.assignTimestampsAndWatermarks(eventTime)
            .uid("transaction-watermarks")
            .keyBy(event -> EventCodec.decode(event.f1).path("transaction").path("account_id").asText())
            .process(new AccountScorer(rulesPath, rules.windowSeconds() * 1000L, rules.dedupSeconds()))
            .name("Score by account").uid("account-score");

        sink(scored, brokers, TOPIC + "scored.v1", true);
        sink(validated.getSideOutput(AccountScorer.INVALID).union(scored.getSideOutput(AccountScorer.INVALID)),
            brokers, TOPIC + "invalid.v1", false);
        sink(scored.getSideOutput(AccountScorer.LATE), brokers, TOPIC + "late.v1", false);
        environment.execute("FraudStream online scoring");
    }

    private static void sink(DataStream<String> stream, String brokers, String topic, boolean decision) {
        var records = KafkaRecordSerializationSchema.<String>builder()
            .setTopic(topic)
            .setValueSerializationSchema(value -> value.getBytes(StandardCharsets.UTF_8));
        if (decision) {
            records.setKeySerializationSchema(value -> EventCodec.decode(value).path("transaction_id")
                .asText().getBytes(StandardCharsets.UTF_8));
        }
        stream.sinkTo(KafkaSink.<String>builder().setBootstrapServers(brokers)
            .setDeliveryGuarantee(DeliveryGuarantee.AT_LEAST_ONCE)
            .setRecordSerializer(records.build()).build()).name(topic).uid(topic);
    }

    private static final class RawDeserializer implements KafkaRecordDeserializationSchema<Tuple4<String, Integer, Long, byte[]>> {
        @Override
        public void deserialize(ConsumerRecord<byte[], byte[]> record, Collector<Tuple4<String, Integer, Long, byte[]>> output) {
            // Flink's tuple serializer requires a non-null value. Empty bytes also fail validation.
            byte[] value = record.value() == null ? new byte[0] : record.value();
            output.collect(Tuple4.of(record.topic(), record.partition(), record.offset(), value));
        }

        @Override
        public TypeInformation<Tuple4<String, Integer, Long, byte[]>> getProducedType() {
            return Types.TUPLE(Types.STRING, Types.INT, Types.LONG, Types.PRIMITIVE_ARRAY(Types.BYTE));
        }
    }

    private static final class Validate extends ProcessFunction<Tuple4<String, Integer, Long, byte[]>, Tuple2<Long, String>> {
        @Override
        public void processElement(Tuple4<String, Integer, Long, byte[]> raw, Context context,
                                   Collector<Tuple2<Long, String>> output) {
            Map<String, Object> source = EventCodec.source(raw.f0, raw.f1, raw.f2);
            try {
                ObjectNode input = EventCodec.validate(raw.f3);
                output.collect(Tuple2.of(EventCodec.eventTime(input), EventCodec.envelope(input, source)));
            } catch (IOException | IllegalArgumentException | DateTimeException | ArithmeticException invalid) {
                context.output(AccountScorer.INVALID, EventCodec.rejection(source, "INVALID", "INVALID_TRANSACTION", null));
            }
        }
    }
}
