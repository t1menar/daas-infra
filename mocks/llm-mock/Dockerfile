FROM python:3.12-slim AS build
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-slim
RUN groupadd --gid 10001 daas \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin daas
COPY --from=build /install /usr/local
WORKDIR /app
COPY app.py catalog.py config.py embedding.py logsetup.py mockscript.py responses.py ./
COPY fixtures /fixtures
USER daas
ENV PYTHONUNBUFFERED=1 \
    DAAS_LLM_MOCK_ADDR=:8090 \
    DAAS_LLM_MOCK_FIXTURES=/fixtures \
    DAAS_EMBEDDING_DIM=1024 \
    DAAS_LOG_LEVEL=info
EXPOSE 8090
HEALTHCHECK --interval=5s --timeout=3s --retries=20 \
    CMD ["python", "-c", "import os,urllib.request; port=os.environ.get('DAAS_LLM_MOCK_ADDR',':8090').rsplit(':',1)[-1]; urllib.request.urlopen('http://127.0.0.1:'+port+'/healthz', timeout=2)"]
CMD ["python", "app.py"]
