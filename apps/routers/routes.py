from apps.analytics.views import router as analytics_routers
from apps.analytics import BASE_ROUTE as analytics_route
from apps.ai_service.views import router as ai_router
from apps.ai_service import BASE_ROUTE as ai_route
# from apps.garmin.views import router as garmin_router
# from apps.garmin import BASE_ROUTE as garmin_route
from fastapi import APIRouter

api_router = APIRouter()

api_router.include_router(ai_router, prefix=ai_route)
api_router.include_router(analytics_routers, prefix=analytics_route)
# api_router.include_router(garmin_router, prefix=garmin_route)
