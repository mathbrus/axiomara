"""FastAPI application module for the DeepAlpha Research API.

This module provides the main API endpoints for interacting with the DeepAlpha Research
platform, including data retrieval, experiment management, and performance tracking.
"""

import logging
from datetime import datetime
from typing import List

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from api.db_config import DB_URL
from api.pubsub import publish_command
from api.response_models import (
    OHLCVAvailability,
    OHLCVTimeRange,
    OHLCVModel,
    PerformanceModel,
    ExperimentsModel,
    TrialsModel,
)
from api.requests_models import (
    OHLCVRequest,
    OHLCVTimeRangeRequest,
    PerformanceRequest,
    TrialsRequest,
    ExperimentConfig,
)
from api.utils import table_exists, get_available_tables, parse_ohlcv_tables

logger = logging.getLogger(__name__)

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

engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ------ trials ------
@app.get("/api/performance/{trial_id}", response_model=List[PerformanceModel])
def get_performance(request: PerformanceRequest):
    """Query performance data for a given trial.

    Args:
    ----
        request: The request containing the trial ID.

    Returns:
    -------
        List[PerformanceModel]: A list of performance metrics for the specified trial.

    Raises:
    ------
        HTTPException: If the trial data is not found or a database error occurs.

    """
    try:
        table_name = PerformanceModel.get_table_name(trial_id=request.trial_id)

        if not table_exists(engine, table_name):
            # Get available trials
            available_tables = get_available_tables(engine, "performance")
            error_msg = f"No performance data found for trial '{request.trial_id}'. "
            if available_tables:
                error_msg += (
                    f"Available trials: "
                    f"{[t.split('.')[1] for t in available_tables]}"
                )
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
                    detail=f"No performance data found for trial {request.trial_id}",
                )
            return rows

    except OperationalError as e:
        logger.error(f"Database error while querying performance data: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")


@app.get("/api/available/trials/", response_model=List[TrialsModel])
def get_available_trials(request: TrialsRequest = Depends()):
    """Get all available trials for a given experiment.

    Args:
    ----
        request: The request containing the experiment ID.

    Returns:
    -------
        List[TrialsModel]: A list of all available trials for the specified experiment.

    Raises:
    ------
        HTTPException: If the experiment data is not found or a database error occurs.

    """
    try:
        table_name = TrialsModel.get_table_name()

        if not table_exists(engine, table_name):
            raise HTTPException(
                status_code=404, detail="No trials found in the database"
            )

        query = f"""
            SELECT * FROM "{table_name}"
            WHERE experiment_id = :experiment_id
            ORDER BY created_at DESC
        """

        with SessionLocal() as session:
            result = session.execute(
                text(query), {"experiment_id": request.experiment_id}
            )
            rows = result.fetchall()
            return rows

    except OperationalError as e:
        logger.error(f"Database error while querying trials: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")


# ------ experiments ------
@app.post("/api/run-experiment")
def run_experiment(request: ExperimentConfig):
    """Dispatch a new experiment configuration to be processed.

    Args:
    ----
        request: The experiment configuration containing parameters for the experiment.

    Returns:
    -------
        dict: A status message indicating the experiment was dispatched.

    """
    body = request.model_dump_json()
    publish_command("run_experiment", body)
    return {"status": "dispatched"}


@app.get("/api/available/experiments/", response_model=List[ExperimentsModel])
def get_available_experiments():
    """Get all available experiments.

    Returns
    -------
        List[ExperimentsModel]: A list of all available experiments.

    Raises
    ------
        HTTPException: If an unexpected error occurs while retrieving the data.

    """
    try:
        table_name = ExperimentsModel.get_table_name()

        if not table_exists(engine, table_name):
            raise HTTPException(
                status_code=404, detail="No experiments found in the database"
            )

        query = f"""
            SELECT * FROM "{table_name}"
            ORDER BY created_at DESC
        """

        with SessionLocal() as session:
            result = session.execute(text(query))
            rows = result.fetchall()
            return rows

    except OperationalError as e:
        logger.error(f"Database error while querying experiments: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")


# ------ data (ohlcv) ------
@app.get("/api/ohlcv/", response_model=List[OHLCVModel])
def get_ohlcv(request: OHLCVRequest = Depends()):
    """Query OHLCV data for a given exchange, pair, and time range.

    Args:
    ----
        request: The request containing exchange, pair, and time range parameters.

    Returns:
    -------
        List[OHLCVModel]: A list of OHLCV data points matching the query parameters.

    Raises:
    ------
        HTTPException: If the requested data is not found or a database error occurs.

    """
    try:
        table_name = OHLCVModel.get_table_name(
            exchange=request.exchange, pair=request.pair
        )

        if not table_exists(engine, table_name):
            # Get available tables for this exchange
            available_tables = get_available_tables(engine, f"ohlcv_{request.exchange}")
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
        # Assuming timestamps are in milliseconds, convert to seconds first
        start_dt = datetime.fromtimestamp(request.start / 1000)
        end_dt = datetime.fromtimestamp(request.end / 1000)

        query = f"""
            SELECT * FROM "{table_name}"
            WHERE timestamp >= :start AND timestamp <= :end
            ORDER BY timestamp
        """

        with SessionLocal() as session:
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


@app.get("/api/available/ohlcv/", response_model=OHLCVAvailability)
def get_available_ohlcv():
    """Get available OHLCV data combinations.

    Returns
    -------
        OHLCVAvailability: A structured object containing exchanges and available pairs.

    Raises
    ------
        HTTPException: If an unexpected error occurs while retrieving the data.

    """
    try:
        tables = get_available_tables(engine, "ohlcv")
        parsed_data = parse_ohlcv_tables(tables)
        return OHLCVAvailability(
            exchanges=list(parsed_data.keys()), pairs_by_exchange=parsed_data
        )
    except Exception as e:
        logger.error(f"Error while getting available OHLCV data: {str(e)}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred")


@app.get("/api/ohlcv/timerange/", response_model=OHLCVTimeRange)
def get_ohlcv_time_range(request: OHLCVTimeRangeRequest):
    """Get the time range of available OHLCV data for a given exchange and pair.

    Args:
    ----
        request: The request containing exchange and pair parameters.

    Returns:
    -------
        OHLCVTimeRange: The time range of available data.

    Raises:
    ------
        HTTPException: If the data is not found or a database error occurs.

    """
    try:
        table_name = OHLCVModel.get_table_name(
            exchange=request.exchange, pair=request.pair
        )

        if not table_exists(engine, table_name):
            # Get available tables for this exchange
            available_tables = get_available_tables(engine, f"ohlcv_{request.exchange}")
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

        query = f"""
            SELECT MIN(timestamp) as min_timestamp, MAX(timestamp) as max_timestamp
            FROM "{table_name}"
        """

        with SessionLocal() as session:
            result = session.execute(text(query))
            row = result.fetchone()
            if not row or row[0] is None or row[1] is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"No data found for {request.exchange} {request.pair}",
                )

            return OHLCVTimeRange(min_timestamp=row[0], max_timestamp=row[1])

    except OperationalError as e:
        logger.error(f"Database error while querying OHLCV time range: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")
