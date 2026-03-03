from typing import Any, Dict, Optional
from pydantic import BaseModel


class CurrentWeatherResponse(BaseModel):
    lat: float
    lon: float
    time: str
    temperature: float
    wind_speed: float
    pressure: float
    units: Dict[str, str]


class ForecastAtTimeResponse(BaseModel):
    city: str
    lat: float
    lon: float
    timezone: Optional[str] = None
    requested_time: str
    matched_time: str
    values: Dict[str, Any]
    units: Dict[str, Any]
