FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml ./
COPY relay_ndr/ ./relay_ndr/
RUN python -m pip install --no-cache-dir .

COPY alembic.ini ./
COPY migrations/ ./migrations/
USER 10001:10001
EXPOSE 8000
CMD ["uvicorn", "relay_ndr.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
