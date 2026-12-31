FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install .
RUN useradd --create-home --uid 10001 app
USER app
CMD ["uvicorn","fraud_api.main:create_app","--factory","--host","0.0.0.0","--port","8000"]
