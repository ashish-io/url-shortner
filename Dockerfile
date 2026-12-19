FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv/app

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

RUN useradd --system --uid 10001 appuser \
    && mkdir /data && chown appuser /data

COPY app/ app/
COPY frontend/ frontend/
USER appuser
EXPOSE 8000
CMD ["sh", "-c", "exec python -m uvicorn app.core.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
