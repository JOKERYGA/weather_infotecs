from fastapi import APIRouter, HTTPException, Request

from src.tracked_cities.schemas import AddCityRequest, TrackedCityResponse
from src.tracked_cities.repository import InMemoryCityRepository
from src.tracked_cities.scheduler import refresh_city
from src.weather.exceptions import ProviderError

router = APIRouter(prefix="/tracked-cities", tags=["tracked-cities"])


def to_response(c) -> TrackedCityResponse:
    return TrackedCityResponse(
        name=c.name,
        lat=c.lat,
        lon=c.lon,
        timezone=c.timezone,
        last_updated=c.last_updated.isoformat() if c.last_updated else None,
    )


@router.post("", response_model=TrackedCityResponse)
async def add_city(req: AddCityRequest, request: Request):
    repo: InMemoryCityRepository = request.app.state.repo
    city = repo.upsert(req.name, req.lat, req.lon)
    try:
        await refresh_city(city)
    except ProviderError as e:
        raise HTTPException(status_code=502, detail=str(e))
    return to_response(city)


@router.get("", response_model=list[TrackedCityResponse])
async def list_cities(request: Request):
    repo: InMemoryCityRepository = request.app.state.repo
    return [to_response(c) for c in repo.list()]
