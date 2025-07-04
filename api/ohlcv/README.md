# OHLCV API Endpoints

This folder contains request and response models for OHLCV market data endpoints.

## Future Endpoint Implementation

When endpoints are factored out from `main.py`, they can use the centralized database session:

```python
# Example future endpoint implementation
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.exc import OperationalError

from api.db_utils import get_db_session, table_exists, get_available_tables, parse_ohlcv_tables
from api.ohlcv.requests_models import OHLCVRequest, OHLCVTimeRangeRequest
from api.ohlcv.response_models import OHLCVModel, OHLCVAvailability, OHLCVTimeRange

router = APIRouter(prefix="/api", tags=["ohlcv"])

@router.get("/ohlcv/", response_model=List[OHLCVModel])
def get_ohlcv(request: OHLCVRequest = Depends()):
    """Query OHLCV data for a given exchange, pair, and time range."""
    try:
        table_name = OHLCVModel.get_table_name(
            exchange=request.exchange, pair=request.pair
        )

        if not table_exists(table_name):
            available_tables = get_available_tables(f"ohlcv_{request.exchange}")
            error_msg = (
                f"No OHLCV data found for exchange '{request.exchange}' "
                f"and pair '{request.pair}'. "
            )
            if available_tables:
                error_msg += (
                    f"Available pairs for {request.exchange}: "
                    f"{[t.split('_')[-1] for t in available_tables]}"
                )
            raise HTTPException(status_code=404, detail=error_msg)

        # Convert integer timestamps to datetime objects
        start_dt = datetime.fromtimestamp(request.start / 1000)
        end_dt = datetime.fromtimestamp(request.end / 1000)

        with get_db_session() as session:
            query = f"""
                SELECT * FROM "{table_name}"
                WHERE timestamp >= :start AND timestamp <= :end
                ORDER BY timestamp
            """
            result = session.execute(text(query), {"start": start_dt, "end": end_dt})
            rows = result.fetchall()

            if not rows:
                raise HTTPException(
                    status_code=404,
                    detail=(
                        f"No data found in the specified time range and for exchange "
                        f"{request.exchange} and pair {request.pair}"
                    ),
                )
            return rows

    except OperationalError as e:
        logger.error(f"Database error while querying OHLCV data: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")

@router.get("/available/ohlcv/", response_model=OHLCVAvailability)
def get_available_ohlcv():
    """Get available OHLCV data combinations."""
    try:
        tables = get_available_tables("ohlcv")
        parsed_data = parse_ohlcv_tables(tables)
        return OHLCVAvailability(
            exchanges=list(parsed_data.keys()), pairs_by_exchange=parsed_data
        )
    except Exception as e:
        logger.error(f"Error while getting available OHLCV data: {str(e)}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred")
```

## Available Models

- **Request Models**: `OHLCVRequest`, `OHLCVTimeRangeRequest`
- **Response Models**: `OHLCVAvailability`, `OHLCVTimeRange`, `OHLCVModel` (imported from shared library)
