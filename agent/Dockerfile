FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY agent/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy agent service code (including prompts)
COPY agent/ .

# Copy comprehensive codebase from trading engine
# This includes interfaces, implementations, and example strategies
# Structure mirrors the original for proper imports

# Base strategy and parameters
COPY deepalpharesearch/strategy/strategy.py /app/codebase/deepalpharesearch/strategy/strategy.py

# Trading modules
COPY deepalpharesearch/trading/order.py /app/codebase/deepalpharesearch/trading/order.py
COPY deepalpharesearch/trading/signal.py /app/codebase/deepalpharesearch/trading/signal.py
COPY deepalpharesearch/trading/enums.py /app/codebase/deepalpharesearch/trading/enums.py

# Data module
COPY deepalpharesearch/data/market_data.py /app/codebase/deepalpharesearch/data/market_data.py

# Shared utilities
COPY shared/logging/logs.py /app/codebase/shared/logging/logs.py

# Example strategy implementations (for reference patterns)
COPY deepalpharesearch/strategy/example_implementations/ /app/codebase/deepalpharesearch/strategy/example_implementations/

# Create __init__.py files for proper package structure
RUN mkdir -p /app/codebase/deepalpharesearch/strategy && \
    mkdir -p /app/codebase/deepalpharesearch/trading && \
    mkdir -p /app/codebase/deepalpharesearch/data && \
    mkdir -p /app/codebase/shared/logging && \
    touch /app/codebase/__init__.py && \
    touch /app/codebase/deepalpharesearch/__init__.py && \
    touch /app/codebase/deepalpharesearch/strategy/__init__.py && \
    touch /app/codebase/deepalpharesearch/trading/__init__.py && \
    touch /app/codebase/deepalpharesearch/data/__init__.py && \
    touch /app/codebase/shared/__init__.py && \
    touch /app/codebase/shared/logging/__init__.py

# Set PYTHONPATH so codebase can be imported for validation
ENV PYTHONPATH=/app/codebase:$PYTHONPATH

EXPOSE 8001

CMD ["uvicorn", "agent.main:app", "--host", "0.0.0.0", "--port", "8001"]

