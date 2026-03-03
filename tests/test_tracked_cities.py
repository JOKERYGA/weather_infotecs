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
        "time": ["2026-03-03T00:00", "2026-03-03T01:00"],
        "temperature_2m": [0.0, 1.0],
        "relative_humidity_2m": [80, 81],
        "windspeed_10m": [2.0, 2.2],
        "precipitation": [0.0, 0.1],
    },
}


@respx.mock
async def test_add_city_and_list(ac):
    # add city triggers forecast refresh once
    respx.get(OPEN_METEO_URL).mock(return_value=httpx.Response(200, json=FORECAST_JSON))

    r = await ac.post("/tracked-cities", json={"name": "Moscow", "lat": 55.75, "lon": 37.62})
    assert r.status_code == 200
    added = r.json()
    assert added["name"] == "Moscow"
    assert added["timezone"] == "Europe/Moscow"
    assert added["last_updated"] is not None

    r2 = await ac.get("/tracked-cities")
    assert r2.status_code == 200
    lst = r2.json()
    assert isinstance(lst, list)
    assert any(x["name"] == "Moscow" for x in lst)


@respx.mock
async def test_add_city_provider_fail(ac):
    respx.get(OPEN_METEO_URL).mock(return_value=httpx.Response(500, json={"error": "fail"}))

    r = await ac.post("/tracked-cities", json={"name": "Moscow", "lat": 55.75, "lon": 37.62})
    assert r.status_code == 502
