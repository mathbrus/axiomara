from fastapi import FastAPI, Query, HTTPException
from typing import List, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from shared.models import OHLCVModel, PerformanceModel
from shared.config import Config

config = Config()
print(config.database_url())

app = FastAPI()

engine = create_engine(config.database_url(), connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@app.get("/ohlcv/", response_model=List[OHLCVModel])
def get_ohlcv(
    exchange: str = Query(..., description="Exchange name"),
    pair: str = Query(..., description="Trading pair"),
    start: int = Query(..., description="Start timestamp (inclusive)"),
    end: int = Query(..., description="End timestamp (inclusive)")
):
    """
    Query OHLCV data for a given exchange, pair, and time range.
    """
    table_name = OHLCVModel.get_table_name({"exchange": exchange, "pair": pair})
    query = f"""
        SELECT * FROM "{table_name}"
        WHERE timestamp >= :start AND timestamp <= :end
        ORDER BY timestamp
    """
    with SessionLocal() as session:
        result = session.execute(text(query), {"start": start, "end": end})
        rows = result.fetchall()
        if not rows:
            return []
        # Map to Pydantic model
        return [OHLCVModel(**dict(row)) for row in rows]

@app.get("/performance/", response_model=List[PerformanceModel])
def get_performance(
    strategy_name: str = Query(..., description="Strategy name"),
    experiment_id: str = Query(..., description="Experiment ID"),
    trial_id: str = Query(..., description="Trial ID")
):
    """
    Query performance data for a given strategy/experiment/trial.
    """
    table_name = PerformanceModel.get_table_name({"strategy_name": strategy_name, "experiment_id": experiment_id, "trial_id": trial_id})
    query = f"""
        SELECT * FROM "{table_name}"
        ORDER BY timestamp
    """
    with SessionLocal() as session:
        result = session.execute(text(query))
        rows = result.fetchall()
        if not rows:
            return []
        return [PerformanceModel(**dict(row)) for row in rows] 