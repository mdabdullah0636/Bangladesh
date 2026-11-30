FROM python:3.11-slim
WORKDIR /app
COPY packages/bangladesh-api /app/package
COPY packages/bangladesh-data /app/data-package
COPY packages/bangladesh-schema /app/schema-package
RUN pip install --no-cache-dir /app/schema-package /app/data-package /app/package
EXPOSE 8000
CMD ["uvicorn", "bangladesh_api.app:app", "--host", "0.0.0.0", "--port", "8000"]
