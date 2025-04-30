from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import OperationalError
import logging

from api.utils import table_exists, get_available_tables, parse_ohlcv_tables, parse_performance_tables
from api.models import OHLCVAvailability, PerformanceAvailability
from shared.models import OHLCVModel, PerformanceModel
from shared.config_parser import Config

logger = logging.getLogger(__name__)
config = Config()

# Move these to a separate config file
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
    try:
        table_name = OHLCVModel.get_table_name({"exchange": exchange, "pair": pair})
        
        if not table_exists(engine, table_name):
            # Get available tables for this exchange
            available_tables = get_available_tables(engine, f"ohlcv_{exchange}")
            error_msg = f"No OHLCV data found for exchange '{exchange}' and pair '{pair}'. "
            if available_tables:
                error_msg += f"Available pairs for {exchange}: {[t.split('_')[-1] for t in available_tables]}"
            raise HTTPException(status_code=404, detail=error_msg)

        query = f"""
            SELECT * FROM "{table_name}"
            WHERE timestamp >= :start AND timestamp <= :end
            ORDER BY timestamp
        """
        
        with SessionLocal() as session:
            result = session.execute(text(query), {"start": start, "end": end})
            rows = result.fetchall()
            if not rows:
                raise HTTPException(
                    status_code=404,
                    detail=f"No data found in the specified time range for {exchange} {pair}"
                )
            
            return rows
            
    except OperationalError as e:
        logger.error(f"Database error while querying OHLCV data: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")

@app.get("/performance/", response_model=List[PerformanceModel])
def get_performance(
    strategy_name: str = Query(..., description="Strategy name"),
    experiment_id: str = Query(..., description="Experiment ID"),
    trial_id: str = Query(..., description="Trial ID")
):
    """
    Query performance data for a given strategy/experiment/trial.
    """
    try:
        table_name = PerformanceModel.get_table_name({
            "strategy_name": strategy_name,
            "experiment_id": experiment_id,
            "trial_id": trial_id
        })
        
        if not table_exists(engine, table_name):
            # Get available strategies
            available_strategies = get_available_tables(engine, "performance_")
            error_msg = f"No performance data found for strategy '{strategy_name}', experiment '{experiment_id}', trial '{trial_id}'. "
            if available_strategies:
                error_msg += f"Available strategies: {[t.split('_')[1] for t in available_strategies]}"
            raise HTTPException(status_code=404, detail=error_msg)

        query = f"""
            SELECT * FROM "{table_name}"
            ORDER BY timestamp
        """
        
        with SessionLocal() as session:
            result = session.execute(text(query))
            rows = result.fetchall()
            if not rows:
                raise HTTPException(
                    status_code=404,
                    detail=f"No performance data found for {strategy_name} (experiment: {experiment_id}, trial: {trial_id})"
                )
            return rows
            
    except OperationalError as e:
        logger.error(f"Database error while querying performance data: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")

@app.get("/available/ohlcv/", response_model=OHLCVAvailability)
def get_available_ohlcv():
    """
    Get available OHLCV data combinations.
    Returns a structured object with exchanges and their available pairs.
    """
    try:
        tables = get_available_tables(engine, "ohlcv")
        parsed_data = parse_ohlcv_tables(tables)
        return OHLCVAvailability(
            exchanges=list(parsed_data.keys()),
            pairs_by_exchange=parsed_data
        )
    except Exception as e:
        logger.error(f"Error while getting available OHLCV data: {str(e)}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred")

@app.get("/available/performance/", response_model=PerformanceAvailability)
def get_available_performance():
    """
    Get available performance data combinations.
    Returns a structured object with strategies, experiments, and trials.
    """
    try:
        tables = get_available_tables(engine, "performance")
        parsed_data = parse_performance_tables(tables)
        return parsed_data
    except Exception as e:
        logger.error(f"Error while getting available performance data: {str(e)}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred") 