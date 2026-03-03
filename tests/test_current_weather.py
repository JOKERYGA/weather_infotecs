import httpx
import respx

from src.config import OPEN_METEO_URL


@respx.mock
async def test_current_weather_ok(ac):
    respx.get(OPEN_METEO_URL).mock(
        return_value=httpx.Response(
            200,
            json={
                "current": {
                    "time": "2026-03-03T12:00",
                    "temperature_2m": 1.2,
                    "windspeed_10m": 3.4,
                    "pressure_msl": 1005.6,
                },
                "current_units": {
                    "time": "iso8601",
                    "temperature_2m": "°C",
                    "windspeed_10m": "m/s",
                    "pressure_msl": "hPa",
                },
            },
        )
    )

    r = await ac.get("/weather/current", params={"lat": 55.75, "lon": 37.62})
    assert r.status_code == 200
    data = r.json()

    assert data["lat"] == 55.75
    assert data["lon"] == 37.62
    assert data["temperature"] == 1.2
    assert data["wind_speed"] == 3.4
    assert data["pressure"] == 1005.6
    assert "units" in data


@respx.mock
async def test_current_weather_provider_fail(ac):
    respx.get(OPEN_METEO_URL).mock(return_value=httpx.Response(500, json={"error": "fail"}))

    r = await ac.get("/weather/current", params={"lat": 55.75, "lon": 37.62})
    assert r.status_code == 502
