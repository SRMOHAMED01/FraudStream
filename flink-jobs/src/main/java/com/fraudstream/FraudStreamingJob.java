package com.fraudstream;

import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fraudstream.rules.RuleSet;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.DateTimeException;
import java.util.Map;
import org.apache.flink.api.common.eventtime.BoundedOutOfOrdernessWatermarks;
import org.apache.flink.api.common.eventtime.WatermarkGenerator;
import org.apache.flink.api.common.eventtime.WatermarkOutput;
import org.apache.flink.api.common.eventtime.WatermarkStrategy;
import org.apache.flink.api.common.eventtime.WatermarksWithIdleness;
import org.apache.flink.api.common.restartstrategy.RestartStrategies;
import org.apache.flink.api.common.time.Time;
import org.apache.flink.api.common.typeinfo.TypeInformation;
import org.apache.flink.api.java.tuple.Tuple2;
import org.apache.flink.api.java.tuple.Tuple3;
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
        environment.enableCheckpointing(parameters.getLong("checkpoint-interval-ms", 10_000L));
        environment.setRestartStrategy(RestartStrategies.failureRateRestart(12, Time.minutes(5), Time.seconds(5)));
        environment.getCheckpointConfig().setCheckpointStorage(
            parameters.get("checkpoint-uri", "file:///tmp/flink-checkpoints"));
        KafkaSource<Tuple3<Long, Boolean, String>> source = KafkaSource
            .<Tuple3<Long, Boolean, String>>builder()
            .setBootstrapServers(brokers)
            .setTopics(TOPIC + "raw.v1")
            .setGroupId("fraudstream-scoring-v1")
            .setStartingOffsets(OffsetsInitializer.earliest())
            .setDeserializer(new TransactionDeserializer())
            .build();

        SingleOutputStreamOperator<Tuple2<Long, String>> validated = environment
            .fromSource(source, partitionWatermarks(
                Duration.ofSeconds(rules.outOfOrderSeconds()), Duration.ofSeconds(rules.idleSeconds())),
                "Raw transactions").uid("raw-transactions")
            .process(new RouteValidation()).name("Route validated transactions").uid("validate-transaction");
        SingleOutputStreamOperator<String> scored = validated
            .keyBy(event -> EventCodec.decode(event.f1).path("transaction").path("account_id").asText())
            .process(new AccountScorer(rulesPath, rules.windowSeconds() * 1000L, rules.dedupSeconds()))
            .name("Score by account").uid("account-score");

        sink(scored, brokers, TOPIC + "scored.v1", true);
        sink(validated.getSideOutput(AccountScorer.INVALID).union(scored.getSideOutput(AccountScorer.INVALID)),
            brokers, TOPIC + "invalid.v1", false);
        sink(scored.getSideOutput(AccountScorer.LATE), brokers, TOPIC + "late.v1", false);
        environment.execute("FraudStream online scoring");
    }

    private static WatermarkStrategy<Tuple3<Long, Boolean, String>> partitionWatermarks(Duration delay, Duration idle) {
        WatermarkStrategy<Tuple3<Long, Boolean, String>> strategy = context -> new WatermarkGenerator<>() {
            private final WatermarkGenerator<Tuple3<Long, Boolean, String>> validEvents =
                new WatermarksWithIdleness<>(new BoundedOutOfOrdernessWatermarks<>(delay), idle);

            @Override
            public void onEvent(Tuple3<Long, Boolean, String> event, long timestamp, WatermarkOutput output) {
                if (event.f1) {
                    validEvents.onEvent(event, timestamp, output);
                }
            }

            @Override
            public void onPeriodicEmit(WatermarkOutput output) {
                validEvents.onPeriodicEmit(output);
            }
        };
        return strategy.withTimestampAssigner((event, previous) -> event.f0);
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

    private static final class TransactionDeserializer implements KafkaRecordDeserializationSchema<Tuple3<Long, Boolean, String>> {
        @Override
        public void deserialize(ConsumerRecord<byte[], byte[]> record, Collector<Tuple3<Long, Boolean, String>> output) {
            Map<String, Object> source = EventCodec.source(record.topic(), record.partition(), record.offset());
            try {
                ObjectNode input = EventCodec.validate(record.value());
                output.collect(Tuple3.of(EventCodec.eventTime(input), true, EventCodec.envelope(input, source)));
            } catch (IOException | IllegalArgumentException | DateTimeException | ArithmeticException invalid) {
                output.collect(Tuple3.of(Math.max(0, record.timestamp()), false,
                    EventCodec.rejection(source, "INVALID", "INVALID_TRANSACTION", null)));
            }
        }

        @Override
        public TypeInformation<Tuple3<Long, Boolean, String>> getProducedType() {
            return Types.TUPLE(Types.LONG, Types.BOOLEAN, Types.STRING);
        }
    }

    private static final class RouteValidation extends ProcessFunction<Tuple3<Long, Boolean, String>, Tuple2<Long, String>> {
        @Override
        public void processElement(Tuple3<Long, Boolean, String> event, Context context,
                                   Collector<Tuple2<Long, String>> output) {
            if (event.f1) {
                output.collect(Tuple2.of(event.f0, event.f2));
            } else {
                context.output(AccountScorer.INVALID, event.f2);
            }
        }
    }
}
