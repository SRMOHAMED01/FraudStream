import yaml, os
from kafka.admin import KafkaAdminClient, NewTopic
cfg = yaml.safe_load(open("/app/config/topics.yaml"))
admin = KafkaAdminClient(bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP_SERVERS","kafka:9092"))
existing = set(admin.list_topics())
to_create = [NewTopic(name=t["name"], num_partitions=t.get("partitions",3), replication_factor=t.get("replication_factor",1)) for t in cfg["topics"] if t["name"] not in existing]
if to_create:
    admin.create_topics(to_create, validate_only=False)
print("topics:", admin.list_topics())
