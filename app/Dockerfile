FROM python:3.12-slim-bookworm AS builder

WORKDIR /build

COPY requirements.txt .

RUN python -m venv /opt/venv

RUN /opt/venv/bin/pip install --no-cache-dir \
    -r requirements.txt


FROM python:3.12-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app/src

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd --system appgroup \
    && useradd --system --gid appgroup appuser

COPY --from=builder /opt/venv /opt/venv

COPY --chown=appuser:appgroup src/ .

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=5s \
    --start-period=15s --retries=3 \
    CMD curl -fsS http://localhost:8000/health || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:8000", \
     "--workers", "1", "--access-logfile", "-", \
     "--error-logfile", "-", "app:app"]