"""FastAPI application factory — entry point for the backend."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import settings
from app.database.connection import Base, SessionLocal, engine
from app.database.seed import seed_database
from app.middleware.middleware import RequestIdMiddleware
from app.routes.api import api_router

logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s | %(name)-25s | %(levelname)-7s | %(message)s",
)
logger = logging.getLogger("finops")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: create tables and seed data. Shutdown: cleanup."""
    logger.info("🚀 Starting %s v%s", settings.APP_NAME, settings.APP_VERSION)
    logger.info("📦 Database: %s", settings.DATABASE_URL)

    # Create all tables
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables created")

    # Seed mock data
    db = SessionLocal()
    try:
        seed_database(db)
        logger.info("✅ Mock data seeded successfully")
    except Exception as e:
        logger.error("❌ Seed failed: %s", e)
        db.rollback()
    finally:
        db.close()

    yield

    logger.info("👋 Shutting down %s", settings.APP_NAME)


def create_app() -> FastAPI:
    """Factory function for the FastAPI application."""
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS middleware — allow frontend dev server
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Request ID + timing middleware
    app.add_middleware(RequestIdMiddleware)

    # Mount all API routes under /api/v1
    app.include_router(api_router, prefix=settings.API_PREFIX)

    # Health check
    @app.get("/health")
    def health():
        return {"status": "healthy", "version": settings.APP_VERSION}

    return app


app = create_app()