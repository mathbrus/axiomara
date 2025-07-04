# Trials API Endpoints

This folder contains request and response models for trials-related endpoints.

## Future Endpoint Implementation

When endpoints are factored out from `main.py`, they can use the centralized database session:

```python
# Example future endpoint implementation
from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import OperationalError

from api.db_utils import get_db_session, table_exists, get_available_tables
from api.trials.requests_models import PerformanceRequest
from api.trials.response_models import PerformanceModel

router = APIRouter(prefix="/api", tags=["trials"])

@router.get("/performance/{trial_id}", response_model=List[PerformanceModel])
def get_performance(request: PerformanceRequest):
    """Query performance data for a given trial."""
    try:
        table_name = PerformanceModel.get_table_name(trial_id=request.trial_id)

        if not table_exists(table_name):
            available_tables = get_available_tables("performance")
            error_msg = f"No performance data found for trial '{request.trial_id}'. "
            if available_tables:
                error_msg += f"Available trials: {[t.split('.')[1] for t in available_tables]}"
            raise HTTPException(status_code=404, detail=error_msg)

        with get_db_session() as session:
            query = f'SELECT * FROM "{table_name}" ORDER BY timestamp'
            result = session.execute(text(query))
            rows = result.fetchall()

            if not rows:
                raise HTTPException(
                    status_code=404,
                    detail=f"No performance data found for trial {request.trial_id}",
                )
            return rows

    except OperationalError as e:
        logger.error(f"Database error while querying performance data: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")

## Available Models

- **Request Models**: `PerformanceRequest`, `TrialsRequest`
- **Response Models**: `PerformanceModel`, `TrialsModel` (imported from shared library)
