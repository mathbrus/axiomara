FROM python:3.12-slim

WORKDIR /app

# Copy requirements first to leverage Docker cache
COPY deepalpharesearch/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the trading engine code
COPY deepalpharesearch ./deepalpharesearch

# Copy shared content between api and engine
COPY shared ./shared

# Set Python path to include the root directory
ENV PYTHONPATH=/app

# Run the trading engine
CMD ["python", "deepalpharesearch/main.py"]
