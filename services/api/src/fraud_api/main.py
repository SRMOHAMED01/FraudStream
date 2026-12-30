from fastapi import FastAPI

from .routes import router


def create_app(settings=None):
    app = FastAPI(title="FraudStream API", version="1.0")

    @app.get("/health/live")
    def live():
        return {"status": "ok"}

    @app.get("/health/ready")
    def ready():
        return {"status": "ready"}

    app.include_router(router)
    app.state.settings = settings
    return app


app = create_app()
