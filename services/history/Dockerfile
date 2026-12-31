FROM python:3.11-slim
WORKDIR /app
RUN useradd --create-home --uid 10001 app && mkdir /lake && touch /lake/.history-volume && chown -R app:app /lake
COPY requirements.txt ./
RUN --mount=type=cache,target=/root/.cache/pip pip install -r requirements.txt
COPY history.py ./
USER app
ENTRYPOINT ["python","history.py"]
