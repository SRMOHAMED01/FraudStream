FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install .
RUN useradd --create-home --uid 10001 app
USER app
ENTRYPOINT ["python","-m","fraudgen.main"]
