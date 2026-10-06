FROM python:3.13-slim

WORKDIR /app
COPY backend /app/backend
COPY web /app/web
COPY var /app/var
RUN pip install --no-cache-dir /app/backend

ENV SAQR_DATABASE_PATH=/app/var/saqr.db \
    SAQR_DOCUMENT_PATH=/app/var/documents \
    SAQR_MAILBOX_PATH=/app/var/mailbox \
    SAQR_WEB_PATH=/app/web/src

EXPOSE 4310
CMD ["uvicorn", "saqr.api.app:app", "--host", "0.0.0.0", "--port", "4310"]
