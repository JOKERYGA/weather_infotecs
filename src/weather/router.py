from typing import List

from fastapi import APIRouter, HTTPException, Query, Request

from src.weather.schemas import CurrentWeatherResponse, ForecastAtTimeResponse
from src.weather.exceptions import ProviderError
from src.weather.constants import ForecastField
from src.weather.service import fetch_current, normalize_current, extract_at_time
from src.tracked_cities.repository import InMemoryCityRepository
from src.tracked_cities.scheduler import refresh_city

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("/current", response_model=CurrentWeatherResponse)
async def get_current_weather(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
):
    try:
        payload = await fetch_current(lat, lon)
        return normalize_current(lat, lon, payload)
    except ProviderError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception:
        raise HTTPException(status_code=502, detail="Unexpected provider response")


@router.get("/forecast", response_model=ForecastAtTimeResponse)
async def get_forecast_at_time(
    request: Request,
    city: str = Query(..., min_length=1),
    time: str = Query(..., description="HH:MM or ISO8601 YYYY-MM-DDTHH:MM"),
    fields: List[ForecastField] = Query(..., description="temperature,humidity,wind,precip"),
):
    repo: InMemoryCityRepository = request.app.state.repo
    c = repo.get(city)
    if not c:
        raise HTTPException(status_code=404, detail="City not tracked")

    if not c.times or not c.hourly or not c.hourly_units:
        try:
            await refresh_city(c)
        except ProviderError as e:
            raise HTTPException(status_code=502, detail=str(e))

    if not c.times or not c.hourly or not c.hourly_units:
        raise HTTPException(status_code=502, detail="No forecast data in cache")

    try:
        return extract_at_time(
            city=c.name,
            lat=c.lat,
            lon=c.lon,
            timezone=c.timezone,
            times=c.times,
            hourly=c.hourly,
            hourly_units=c.hourly_units,
            requested_time=time,
            fields=fields,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
