from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime


class HealthCheckResponse(BaseModel):
    status: str = Field(
        ...,
        description="Health status of the AI service",
        examples=["healthy", "degraded", "unhealthy"]
    )
    redis_connected: bool = Field(
        ...,
        description="Status of Redis connection"
    )
    claude_configured: bool = Field(
        ...,
        description="Whether Claude API is properly configured"
    )
    supported_models: List[str] = Field(
        default_factory=list,
        description="List of supported AI models"
    )
    error: Optional[str] = Field(
        None,
        description="Error message if service is unhealthy"
    )
    checked_at: datetime = Field(
        default_factory=datetime.now,
        description="Timestamp of the health check"
    )


class PredictionResponse(BaseModel):
    predictions: List[float] = Field(
        ...,
        description="List of prediction values"
    )
    confidence: float = Field(
        ...,
        description="Confidence level of the prediction",
        ge=0.0,
        le=1.0
    )
    factors: List[str] = Field(
        default_factory=list,
        description="Key factors contributing to the prediction"
    )
    model_version: str = Field(
        ...,
        description="Version of the model used for prediction"
    )
    from_cache: bool = Field(
        ...,
        description="Whether the prediction was served from cache"
    )
    error: Optional[str] = Field(
        None,
        description="Error message if prediction failed"
    )
    raw_response: Optional[str] = Field(
        None,
        description="Raw response from Claude when parsing fails"
    )


class BatchPredictionResponse(BaseModel):
    responses: List[PredictionResponse] = Field(
        ...,
        description="List of prediction responses"
    )
