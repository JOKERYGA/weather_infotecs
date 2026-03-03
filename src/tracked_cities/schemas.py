from typing import Optional
from pydantic import BaseModel, Field


class AddCityRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    lat: float = Field(..., ge=-90, le=90)
    lon: float = Field(..., ge=-180, le=180)


class TrackedCityResponse(BaseModel):
    name: str
    lat: float
    lon: float
    timezone: Optional[str] = None
    last_updated: Optional[str] = None
