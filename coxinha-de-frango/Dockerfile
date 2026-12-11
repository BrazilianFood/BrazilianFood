# Coxinha de Frango 🍗
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    COXINHA_DOCKER=1 \
    COXINHA_HOST=0.0.0.0 \
    COXINHA_PORT=8000 \
    COXINHA_DATA_DIR=/data \
    COXINHA_DOWNLOAD_DIR=/downloads

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app ./app

RUN useradd --create-home --uid 1000 coxinha \
    && mkdir -p /data /downloads \
    && chown -R coxinha:coxinha /data /downloads /usr/local/lib/python3.12/site-packages
USER coxinha

EXPOSE 8000
VOLUME ["/data", "/downloads"]
HEALTHCHECK --interval=60s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/auth')" || exit 1

CMD ["python", "-m", "app"]
