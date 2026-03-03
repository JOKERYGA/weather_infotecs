from typing import Dict, Literal

ForecastField = Literal["temperature", "humidity", "wind", "precip"]

HOURLY_VARS: Dict[ForecastField, str] = {
    "temperature": "temperature_2m",
    "humidity": "relative_humidity_2m",
    "wind": "windspeed_10m",
    "precip": "precipitation",
}

CURRENT_VARS = ["temperature_2m", "windspeed_10m", "pressure_msl"]
