from fastapi import FastAPI
def create_app(settings):
    app = FastAPI()
    @app.get("/health/live")
    def live(): return {"status":"ok"}
    return app
