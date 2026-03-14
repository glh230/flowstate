"""
FlowState - AI-Powered Deep Work Session Tracker
Main FastAPI application entry point
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .database import Base, engine
from .middleware.logging import LoggingMiddleware
from .routers import insights, sessions, stats, users

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: create DB tables on startup."""
    logger.info("Starting FlowState API...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created/verified.")
    yield
    logger.info("FlowState API shutting down.")


app = FastAPI(
    title="FlowState API",
    description="AI-Powered Deep Work Session Tracker",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom logging middleware
app.add_middleware(LoggingMiddleware)

# Include routers
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(sessions.router, prefix="/api/sessions", tags=["sessions"])
app.include_router(insights.router, prefix="/api/insights", tags=["insights"])
app.include_router(stats.router, prefix="/api/stats", tags=["stats"])


@app.get("/api/health", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return JSONResponse({"status": "ok", "service": "flowstate-api", "version": "1.0.0"})
