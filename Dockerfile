FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14

ENV PYTHONPATH=/app \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.lock ./
RUN python -m pip install --no-cache-dir --only-binary=:all: --no-deps -r requirements.lock \
    && python -m pip check
COPY relay_ndr/ ./relay_ndr/

COPY alembic.ini ./
COPY migrations/ ./migrations/
USER 10001:10001
EXPOSE 8000
CMD ["uvicorn", "relay_ndr.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--no-proxy-headers"]
