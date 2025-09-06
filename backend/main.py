"""
FastAPI Backend for Shift Scheduling MVP
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
import uvicorn
from contextlib import asynccontextmanager

from app.routers import constraints, solver, schedules, suggest
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    print("Starting Shift Scheduling API...")
    yield
    # Shutdown
    print("Shutting down Shift Scheduling API...")


app = FastAPI(
    title="Shift Scheduling API",
    description="MVP for shift scheduling with OR-Tools and LLM agents",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Include routers
app.include_router(constraints.router, prefix="/api/constraints", tags=["constraints"])
app.include_router(solver.router, prefix="/api/solver", tags=["solver"])
app.include_router(schedules.router, prefix="/api/schedules", tags=["schedules"])
app.include_router(suggest.router, prefix="/api/suggest", tags=["suggest"])


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Shift Scheduling API is running", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",  # TODO: Add actual DB health check
        "llm": "available",  # TODO: Add actual LLM health check
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if settings.ENVIRONMENT == "development" else False,
    )
