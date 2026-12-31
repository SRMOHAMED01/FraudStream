import psycopg
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from .repository import Repository
from .reports import router as reports_router
from .routes import router
from .settings import Settings
from .workspace import router as workspace_router


def create_app(settings=None, repository=None):
    app = FastAPI(title="FraudStream API", version="1.0")
    app.state.settings = settings if settings is not None else Settings()
    app.state.repository = repository if repository is not None else Repository(app.state.settings.dsn)

    @app.get("/health/live")
    def live():
        return {"status": "ok"}

    @app.get("/health/ready")
    def ready():
        try:
            app.state.repository.ready()
        except psycopg.Error as error:
            raise HTTPException(503, "PostgreSQL is unavailable") from error
        return {"status": "ready"}

    @app.exception_handler(psycopg.OperationalError)
    async def unavailable(_request: Request, _error: psycopg.OperationalError):
        return JSONResponse({"detail": "PostgreSQL is unavailable"}, status_code=503)

    app.include_router(router)
    app.include_router(reports_router)
    app.include_router(workspace_router)
    return app


app = create_app()
