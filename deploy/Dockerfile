FROM python:3.13-slim

WORKDIR /app
COPY backend /app/backend
COPY web /app/web
COPY config /app/config
COPY docs /app/docs
COPY evaluations /app/evaluations
RUN pip install --no-cache-dir /app/backend
RUN mkdir -p /app/var/documents /app/var/mailbox

ENV PYTHONPATH=/app/backend/src \
    SAQR_DATABASE_PATH=/app/var/saqr.db \
    SAQR_DOCUMENT_PATH=/app/var/documents \
    SAQR_MAILBOX_PATH=/app/var/mailbox \
    SAQR_WEB_PATH=/app/web/src

EXPOSE 4310
CMD ["uvicorn", "saqr.api.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "4310"]
