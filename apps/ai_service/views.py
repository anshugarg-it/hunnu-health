from fastapi import APIRouter, HTTPException
from .ai_service import AIServiceServer
from .response_models import *
from .request_models import *

router = APIRouter()
ai_service = AIServiceServer()


@router.post(
    "/predict",
    description="Get prediction from AI model", 
    response_model = PredictionResponse,
    responses = {
        200 : dict(model = PredictionResponse)
    },
    tags=['AI Service'],
)
async def predict(request: PredictionRequest):
    try:
        result = await ai_service.predict(
            input_data=request.input_data,
            model_id=request.model_id,
            metadata=request.metadata
        )

        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/batch-predict",
    description="Get batch predictions from AI models", 
    response_model = BatchPredictionResponse,
    responses = {
        200 : dict(model = BatchPredictionResponse)
    },
    tags=['AI Service'],
)
async def batch_predict(request: BatchPredictionRequest):
    try:
        responses = []

        for req in request.requests:
            result = await ai_service.predict(
                input_data=req.input_data,
                model_id=req.model_id,
                metadata=req.metadata
            )

            responses.append(result)

        return {"responses": responses}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/health",
    description="Health check for AI service", 
    response_model = HealthCheckResponse,
    responses = {
        200 : dict(model = HealthCheckResponse)
    },
    tags=['AI Service'],
)
async def health_check():
    try:
        redis_healthy = ai_service.redis_client.ping()
        model_info = ai_service.model_info.get('claude-3-sonnet')

        return {
            "status": "healthy" if redis_healthy and model_info else "degraded",
            "redis_connected": redis_healthy,
            "claude_configured": bool(model_info),
            "supported_models": list(ai_service.model_info.keys())
        }

    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }
