def inject(records, duplicate_rate=0.0, malformed_rate=0.0, late_rate=0.0):
    for r in records:
        yield r
