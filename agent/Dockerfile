FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY agent/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy agent code
COPY agent ./agent

# Make entrypoint executable
RUN chmod +x /app/agent/entrypoint.sh

# Copy required code from trading engine
# Strategy module
COPY engine/strategy/strategy.py /app/codebase/engine/strategy/strategy.py
COPY engine/strategy/example_implementations/ /app/codebase/engine/strategy/example_implementations/


# Trading module
COPY engine/trading/order.py /app/codebase/engine/trading/order.py
COPY engine/trading/signal.py /app/codebase/engine/trading/signal.py
COPY engine/trading/enums.py /app/codebase/engine/trading/enums.py

# Data module
COPY engine/data/market_data.py /app/codebase/engine/data/market_data.py

# Shared utilities
COPY shared ./shared

# Set PYTHONPATH so agent module and codebase can be imported
ENV PYTHONPATH=/app:/app/codebase:$PYTHONPATH

EXPOSE 8001

ENTRYPOINT ["/app/agent/entrypoint.sh"]
