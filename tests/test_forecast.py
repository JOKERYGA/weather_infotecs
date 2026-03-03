import httpx
import respx

from src.config import OPEN_METEO_URL


FORECAST_JSON = {
    "timezone": "Europe/Moscow",
    "hourly_units": {
        "temperature_2m": "°C",
        "relative_humidity_2m": "%",
        "windspeed_10m": "m/s",
        "precipitation": "mm",
        "time": "iso8601",
    },
    "hourly": {
        "time": [
            "2026-03-03T13:00",
            "2026-03-03T14:00",
            "2026-03-03T15:00",
        ],
        "temperature_2m": [1.0, 2.0, 3.0],
        "relative_humidity_2m": [70, 71, 72],
        "windspeed_10m": [3.0, 3.5, 4.0],
        "precipitation": [0.0, 0.1, 0.0],
    },
}


@respx.mock
async def test_forecast_requires_tracked_city(ac):
    r = await ac.get(
        "/weather/forecast",
        params={"city": "NoCity", "time": "14:00", "fields": ["temperature"]},
    )
    assert r.status_code == 404


@respx.mock
async def test_forecast_at_time_with_selected_fields(ac):
    # 1) POST /tracked-cities -> refresh forecast
    respx.get(OPEN_METEO_URL).mock(return_value=httpx.Response(200, json=FORECAST_JSON))

    r = await ac.post("/tracked-cities", json={"name": "Moscow", "lat": 55.75, "lon": 37.62})
    assert r.status_code == 200

    # 2) GET /weather/forecast: choose only temperature & wind
    r2 = await ac.get(
        "/weather/forecast",
        params={"city": "Moscow", "time": "14:10", "fields": ["temperature", "wind"]},
    )
    assert r2.status_code == 200
    data = r2.json()

    # nearest to 14:10 should be 14:00 in our sample
    assert data["matched_time"] == "2026-03-03T14:00"
    assert "temperature" in data["values"]
    assert "wind" in data["values"]
    assert "humidity" not in data["values"]
    assert "precip" not in data["values"]


@respx.mock
async def test_forecast_invalid_time_format(ac):
    respx.get(OPEN_METEO_URL).mock(return_value=httpx.Response(200, json=FORECAST_JSON))
    await ac.post("/tracked-cities", json={"name": "Moscow", "lat": 55.75, "lon": 37.62})

    r = await ac.get(
        "/weather/forecast",
        params={"city": "Moscow", "time": "bad-time", "fields": ["temperature"]},
    )
    assert r.status_code == 400
