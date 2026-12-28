def run(consumer, repository):
    for msg in consumer:
        repository.apply(msg, None)
