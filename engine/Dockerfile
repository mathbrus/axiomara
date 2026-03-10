FROM python:3.12-slim

WORKDIR /app

# Prevent Python from creating bytecode cache files
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy requirements first to leverage Docker cache
COPY engine/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the trading engine code
COPY engine ./engine

# Copy shared content between api and engine
COPY shared ./shared

# Make entrypoint executable
RUN chmod +x /app/engine/entrypoint.sh

# Set Python path to include the root directory
ENV PYTHONPATH=/app

# Set entrypoint
ENTRYPOINT ["/app/engine/entrypoint.sh"]
