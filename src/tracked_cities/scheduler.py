import asyncio
from datetime import datetime, timezone

from src.tracked_cities.repository import CityCache, InMemoryCityRepository
from src.weather.service import fetch_today_forecast, normalize_today_forecast


async def refresh_city(city: CityCache) -> None:
    payload = await fetch_today_forecast(city.lat, city.lon)
    normalized = normalize_today_forecast(payload)
    city.timezone = normalized["timezone"]
    city.times = normalized["times"]
    city.hourly = normalized["hourly"]
    city.hourly_units = normalized["hourly_units"]
    city.last_updated = datetime.now(timezone.utc)


async def refresher_loop(repo: InMemoryCityRepository, period_seconds: int) -> None:
    while True:
        cities = repo.list()
        if cities:
            await asyncio.gather(*(refresh_city(c) for c in cities), return_exceptions=True)
        await asyncio.sleep(period_seconds)
