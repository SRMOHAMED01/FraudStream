#!/usr/bin/env bash
set -euo pipefail
FLINK=/opt/flink/bin/flink
JAR=${1:-/opt/flink/usrlib/fraudstream.jar}
$FLINK run -c com.fraudstream.FraudStreamingJob "$JAR" \
  --brokers "${KAFKA_BOOTSTRAP_SERVERS:-kafka:9092}" \
  --checkpoint-uri "${FLINK_CHECKPOINT_URI:-file:///tmp/flink-checkpoints}"
