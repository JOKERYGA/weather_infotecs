import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.config import REFRESH_PERIOD_SECONDS
from src.http_client import init_client, close_client
from src.weather.router import router as weather_router
from src.tracked_cities.router import router as tracked_router
from src.tracked_cities.repository import InMemoryCityRepository
from src.tracked_cities.scheduler import refresher_loop


@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    await init_client()
    app.state.repo = InMemoryCityRepository()
    app.state.refresh_task = asyncio.create_task(
        refresher_loop(app.state.repo, REFRESH_PERIOD_SECONDS)
    )

    yield

    # shutdown
    task = getattr(app.state, "refresh_task", None)
    if task:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    await close_client()


app = FastAPI(
    title="Weather Service (FastAPI + Open-Meteo)",
    lifespan=lifespan,
)

app.include_router(weather_router)
app.include_router(tracked_router)
