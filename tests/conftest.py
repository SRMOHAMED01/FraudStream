import pytest


def pytest_addoption(parser):
    parser.addoption("--run-live", action="store_true", help="Run the live Kafka/Flink/PostgreSQL test")


def pytest_collection_modifyitems(config, items):
    if config.getoption("--run-live"):
        return
    for item in items:
        if item.get_closest_marker("live"):
            item.add_marker(pytest.mark.skip(reason="Requires a running Compose stack and --run-live"))
