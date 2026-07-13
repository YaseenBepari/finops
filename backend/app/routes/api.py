"""Router aggregation — mounts all route modules under /api/v1."""

from fastapi import APIRouter

from app.routes.anomalies import router as anomalies_router
from app.routes.filters import router as filters_router
from app.routes.forecasts import router as forecasts_router
from app.routes.optimization import router as optimization_router
from app.routes.overview import router as overview_router
from app.routes.recommendations import router as recommendations_router
from app.routes.teams import router as teams_router

api_router = APIRouter()

api_router.include_router(filters_router)
api_router.include_router(overview_router)
api_router.include_router(teams_router)
api_router.include_router(optimization_router)
api_router.include_router(forecasts_router)
api_router.include_router(anomalies_router)
api_router.include_router(recommendations_router)
