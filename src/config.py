import os

OPEN_METEO_URL = os.getenv("OPEN_METEO_URL", "https://api.open-meteo.com/v1/forecast")
REFRESH_PERIOD_SECONDS = int(os.getenv("REFRESH_PERIOD_SECONDS", "900"))  # 15 минут
REQUEST_TIMEOUT_SECONDS = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "20"))
