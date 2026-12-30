package com.fraudstream;

import com.fasterxml.jackson.databind.JsonNode;
import com.fraudstream.rules.RuleSet;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import org.apache.flink.api.common.state.ListState;
import org.apache.flink.api.common.state.ListStateDescriptor;
import org.apache.flink.api.common.state.MapState;
import org.apache.flink.api.common.state.MapStateDescriptor;
import org.apache.flink.api.common.state.StateTtlConfig;
import org.apache.flink.api.common.time.Time;
import org.apache.flink.api.java.tuple.Tuple2;
import org.apache.flink.configuration.Configuration;
import org.apache.flink.streaming.api.functions.KeyedProcessFunction;
import org.apache.flink.util.Collector;
import org.apache.flink.util.OutputTag;

final class AccountScorer extends KeyedProcessFunction<String, Tuple2<Long, String>, String> {
    static final OutputTag<String> INVALID = new OutputTag<String>("invalid") {};
    static final OutputTag<String> LATE = new OutputTag<String>("late") {};

    private final String rulesPath;
    private final long windowMs;
    private final long dedupSeconds;
    private transient RuleSet rules;
    private transient MapState<String, String> hashes;
    private transient ListState<String> history;

    AccountScorer(String rulesPath, long windowMs, long dedupSeconds) {
        this.rulesPath = rulesPath;
        this.windowMs = windowMs;
        this.dedupSeconds = dedupSeconds;
    }

    @Override
    public void open(Configuration parameters) throws Exception {
        rules = RuleSet.load(rulesPath);
        StateTtlConfig ttl = StateTtlConfig.newBuilder(Time.seconds(dedupSeconds))
            .setUpdateType(StateTtlConfig.UpdateType.OnCreateAndWrite)
            .setStateVisibility(StateTtlConfig.StateVisibility.NeverReturnExpired)
            .build();
        MapStateDescriptor<String, String> hashState = new MapStateDescriptor<>("transaction-hashes", String.class, String.class);
        hashState.enableTimeToLive(ttl);
        hashes = getRuntimeContext().getMapState(hashState);
        ListStateDescriptor<String> historyState = new ListStateDescriptor<>("account-history", String.class);
        historyState.enableTimeToLive(ttl);
        history = getRuntimeContext().getListState(historyState);
    }

    @Override
    public void processElement(Tuple2<Long, String> event, Context context, Collector<String> output) throws Exception {
        JsonNode envelope = EventCodec.decode(event.f1);
        JsonNode transaction = envelope.path("transaction");
        String transactionId = transaction.path("transaction_id").asText().toLowerCase(Locale.ROOT);
        String incomingHash = EventCodec.inputHash(transaction);
        String previousHash = hashes.get(transactionId);
        if (previousHash != null) {
            if (!previousHash.equals(incomingHash)) {
                context.output(INVALID, EventCodec.rejection(
                    envelope.path("source"), "CONFLICT", "INPUT_HASH_MISMATCH", null));
            }
            return;
        }

        long watermark = context.timerService().currentWatermark();
        if (event.f0 <= watermark) {
            context.output(LATE, EventCodec.rejection(envelope.path("source"), "LATE", "BEHIND_WATERMARK", watermark));
            return;
        }

        long cutoff = watermark == Long.MIN_VALUE ? Long.MIN_VALUE : watermark - windowMs;
        List<String> retained = new ArrayList<>();
        List<JsonNode> prior = new ArrayList<>();
        for (String entry : history.get()) {
            JsonNode previous = EventCodec.decode(entry);
            if (EventCodec.eventTime(previous) >= cutoff) {
                retained.add(entry);
                prior.add(previous);
            }
        }
        String decision = EventCodec.decision(envelope, EventCodec.features(transaction, prior, windowMs), incomingHash, rules);
        retained.add(EventCodec.encode(transaction));
        history.update(retained);
        hashes.put(transactionId, incomingHash);
        output.collect(decision);
    }
}
