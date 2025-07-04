# Experiments API Endpoints

This folder contains request and response models for experiment management endpoints.

## Future Endpoint Implementation

When endpoints are factored out from `main.py`, they can use the centralized database session:

```python
# Example future endpoint implementation
from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import OperationalError

from api.db_utils import get_db_session, table_exists
from api.experiments.requests_models import ExperimentConfig
from api.experiments.response_models import ExperimentsModel
from api.pubsub import publish_command

router = APIRouter(prefix="/api", tags=["experiments"])

@router.post("/run-experiment")
def run_experiment(request: ExperimentConfig):
    """Dispatch a new experiment configuration to be processed."""
    body = request.model_dump_json()
    publish_command("run_experiment", body)
    return {"status": "dispatched"}

@router.get("/available/experiments/", response_model=List[ExperimentsModel])
def get_available_experiments():
    """Get all available experiments."""
    try:
        table_name = ExperimentsModel.get_table_name()

        if not table_exists(table_name):
            raise HTTPException(
                status_code=404, detail="No experiments found in the database"
            )

        with get_db_session() as session:
            query = f'SELECT * FROM "{table_name}" ORDER BY created_at DESC'
            result = session.execute(text(query))
            rows = result.fetchall()
            return rows

    except OperationalError as e:
        logger.error(f"Database error while querying experiments: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")
```

## Available Models

- **Request Models**: `ExperimentConfig`, `StrategyConfig`, `TradingConfig`, `TimeConfig`, `SystemConfig`, `DataConfig`, `InitialInvestmentConfig`
- **Response Models**: `ExperimentsModel` (imported from shared library)
