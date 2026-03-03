from datetime import date, datetime
from typing import Any, Dict, List, Optional

import httpx

from src.config import OPEN_METEO_URL, REQUEST_TIMEOUT_SECONDS
from src.http_client import get_client
from src.weather.constants import CURRENT_VARS, HOURLY_VARS, ForecastField
from src.weather.exceptions import ProviderError


def _today_str() -> str:
    return date.today().isoformat()


def pick_nearest_index(times: List[str], requested_time: str) -> int:
    """
    формат запроса: "HH:MM"
    выбираем ближайший час из times
    """
    try:
        if "T" in requested_time:
            req_dt = datetime.fromisoformat(requested_time)
        else:
            base_date = datetime.fromisoformat(times[0]).date()
            hh, mm = requested_time.split(":")
            req_dt = datetime(base_date.year, base_date.month, base_date.day, int(hh), int(mm))
    except Exception as e:
        raise ValueError("Неверный формат ввода данных. Используйте HH:MM.") from e

    parsed = [datetime.fromisoformat(t) for t in times]
    best_i = 0
    best_delta = abs((parsed[0] - req_dt).total_seconds())
    for i in range(1, len(parsed)):
        d = abs((parsed[i] - req_dt).total_seconds())
        if d < best_delta:
            best_delta = d
            best_i = i
    return best_i


async def fetch_current(lat: float, lon: float) -> Dict[str, Any]:
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": ",".join(CURRENT_VARS),
        "timezone": "auto",
        "wind_speed_unit": "ms",
    }
    try:
        r = await get_client().get(OPEN_METEO_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        r.raise_for_status()
        return r.json()
    except httpx.HTTPError as e:
        raise ProviderError("Failed to fetch current weather from provider") from e


async def fetch_today_forecast(lat: float, lon: float) -> Dict[str, Any]:
    today = _today_str()
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": ",".join(HOURLY_VARS.values()),
        "start_date": today,
        "end_date": today,
        "timezone": "auto",
        "wind_speed_unit": "ms",
    }
    try:
        r = await get_client().get(OPEN_METEO_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        r.raise_for_status()
        return r.json()
    except httpx.HTTPError as e:
        raise ProviderError("Failed to fetch forecast from provider") from e


def normalize_current(lat: float, lon: float, payload: Dict[str, Any]) -> Dict[str, Any]:
    cur = payload.get("current")
    units = payload.get("current_units") or {}
    if not cur:
        raise ProviderError("Provider returned no 'current' data")

    return {
        "lat": lat,
        "lon": lon,
        "time": cur["time"],
        "temperature": cur["temperature_2m"],
        "wind_speed": cur["windspeed_10m"],
        "pressure": cur["pressure_msl"],
        "units": {
            "temperature": units.get("temperature_2m", "°C"),
            "wind_speed": units.get("windspeed_10m", "m/s"),
            "pressure": units.get("pressure_msl", "hPa"),
            "time": units.get("time", "iso8601"),
        },
    }


def normalize_today_forecast(payload: Dict[str, Any]) -> Dict[str, Any]:
    hourly = payload.get("hourly") or {}
    times = hourly.get("time")
    if not times:
        raise ProviderError("Provider returned no hourly times")

    return {
        "timezone": payload.get("timezone"),
        "times": times,
        "hourly": {var: hourly.get(var) for var in HOURLY_VARS.values()},
        "hourly_units": payload.get("hourly_units") or {},
    }


def extract_at_time(
    *,
    city: str,
    lat: float,
    lon: float,
    timezone: Optional[str],
    times: List[str],
    hourly: Dict[str, List[float]],
    hourly_units: Dict[str, str],
    requested_time: str,
    fields: List[ForecastField],
) -> Dict[str, Any]:
    idx = pick_nearest_index(times, requested_time)

    values: Dict[str, Any] = {}
    units: Dict[str, Any] = {}

    for f in set(fields):
        var = HOURLY_VARS[f]
        arr = hourly.get(var)
        if arr is None or idx >= len(arr):
            continue
        values[f] = arr[idx]
        units[f] = hourly_units.get(var)

    return {
        "city": city,
        "lat": lat,
        "lon": lon,
        "timezone": timezone,
        "requested_time": requested_time,
        "matched_time": times[idx],
        "values": values,
        "units": units,
    }
