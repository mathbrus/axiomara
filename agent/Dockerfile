FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY agent/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy agent code
COPY agent ./agent

# Copy required code from trading engine
# Strategy module
COPY deepalpharesearch/strategy/strategy.py /app/codebase/deepalpharesearch/strategy/strategy.py
COPY deepalpharesearch/strategy/example_implementations/ /app/codebase/deepalpharesearch/strategy/example_implementations/


# Trading module
COPY deepalpharesearch/trading/order.py /app/codebase/deepalpharesearch/trading/order.py
COPY deepalpharesearch/trading/signal.py /app/codebase/deepalpharesearch/trading/signal.py
COPY deepalpharesearch/trading/enums.py /app/codebase/deepalpharesearch/trading/enums.py

# Data module
COPY deepalpharesearch/data/market_data.py /app/codebase/deepalpharesearch/data/market_data.py

# Shared utilities
COPY shared ./shared

# Set PYTHONPATH so agent module and codebase can be imported
ENV PYTHONPATH=/app:/app/codebase:$PYTHONPATH

EXPOSE 8001

CMD ["uvicorn", "agent.main:app", "--host", "0.0.0.0", "--port", "8001"]
