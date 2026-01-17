"""FastAPI application module for the DeepAlpha Research API.

This module provides the main API endpoints for interacting with the DeepAlpha Research
platform, including data retrieval, experiment management, and performance tracking.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.agent.endpoints import router as agent_router
from api.experiments.endpoints import router as experiments_router
from api.market_data.endpoints import router as market_data_router
from api.strategies.endpoints import router as strategies_router
from api.trials.endpoints import router as trials_router


# Move these to a separate config file
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app = FastAPI(title="Backend API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers from category modules
app.include_router(agent_router)
app.include_router(trials_router)
app.include_router(experiments_router)
app.include_router(market_data_router)
app.include_router(strategies_router)
