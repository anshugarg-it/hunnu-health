from fastapi import APIRouter, Depends
from settings import get_db_session
from .response_models import *
from .request_models import *

router = APIRouter()

@router.get(
    "/health", 
    description="Health Check", 
    response_model = HealthCheckResponse,
    responses = {
        200 : dict(model = HealthCheckResponse)
    },
    tags=['Analytics'],
)
async def health_check():
    return HealthCheckResponse(status="ok")
