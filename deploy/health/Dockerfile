FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN groupadd --gid 10001 daas \
    && useradd --uid 10001 --gid 10001 --create-home --shell /usr/sbin/nologin daas

COPY serve.py /usr/local/bin/daas-health.py

USER daas

HEALTHCHECK --interval=5s --timeout=3s --retries=20 \
    CMD ["python", "-c", "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ['DAAS_HEALTH_PORT']+'/healthz', timeout=2).read()"]

CMD ["python", "/usr/local/bin/daas-health.py"]
