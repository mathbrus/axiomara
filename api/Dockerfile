FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY api .
# Copy shared content between api and engine
COPY shared ./shared
# Copy global config
COPY config.yaml .
# Temporary copy of the database
COPY persisted_data ./persisted_data


EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"] 