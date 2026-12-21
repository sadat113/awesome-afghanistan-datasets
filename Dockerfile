FROM python:3.11-slim

WORKDIR /app

COPY api/requirements.txt ./api/requirements.txt
RUN pip install --no-cache-dir -r api/requirements.txt

COPY afgdata ./afgdata
COPY api ./api
COPY database/afghanistan_datasets.sqlite ./database/afghanistan_datasets.sqlite

EXPOSE 8000
CMD ["uvicorn", "api.server:app", "--host", "0.0.0.0", "--port", "8000"]
