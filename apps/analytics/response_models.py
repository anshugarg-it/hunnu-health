from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime


class HealthCheckResponse(BaseModel):
    status: str = Field(..., description="Health status of the service")
