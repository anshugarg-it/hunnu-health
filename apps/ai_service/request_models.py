from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from enum import Enum


class PredictionRequest(BaseModel):
    model_id: str = 'claude-3-sonnet'
    input_data: List[float]
    metadata: Dict[str, str] = {}


class BatchPredictionRequest(BaseModel):
    requests: List[PredictionRequest]
