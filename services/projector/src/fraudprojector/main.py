from .consumer import ProjectionConsumer
from .repository import Repository
from .settings import ProjectorSettings


def main():
    settings = ProjectorSettings()
    ProjectionConsumer(settings, Repository(settings.dsn)).run()


if __name__ == "__main__":
    main()
