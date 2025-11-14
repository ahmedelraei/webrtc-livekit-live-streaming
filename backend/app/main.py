from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.routes import rooms, stats
from app.services.loadbalancer import load_balancer
from app.database import engine, Base

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for startup and shutdown"""
    # Startup
    logger.info("Starting up LiveKit backend...")
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")
    
    # Initialize load balancer
    await load_balancer.initialize()
    logger.info("Load balancer initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down LiveKit backend...")
    await load_balancer.close()


app = FastAPI(
    title="LiveKit Scalable Streaming API",
    description="Backend API for horizontally scalable live streaming with LiveKit",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(rooms.router)
app.include_router(stats.router)


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "LiveKit Scalable Streaming API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

