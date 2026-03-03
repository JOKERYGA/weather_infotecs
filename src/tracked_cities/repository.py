from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional


@dataclass
class CityCache:
    name: str
    lat: float
    lon: float
    timezone: Optional[str] = None
    last_updated: Optional[datetime] = None
    times: Optional[List[str]] = None
    hourly: Optional[Dict[str, List[float]]] = None
    hourly_units: Optional[Dict[str, str]] = None


class InMemoryCityRepository:
    def __init__(self) -> None:
        self._items: Dict[str, CityCache] = {}

    def upsert(self, name: str, lat: float, lon: float) -> CityCache:
        key = name.strip()
        if key in self._items:
            self._items[key].lat = lat
            self._items[key].lon = lon
        else:
            self._items[key] = CityCache(name=key, lat=lat, lon=lon)
        return self._items[key]

    def get(self, name: str) -> Optional[CityCache]:
        return self._items.get(name.strip())

    def list(self) -> List[CityCache]:
        return list(self._items.values())
