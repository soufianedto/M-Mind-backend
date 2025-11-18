from typing import Union
import logging

from fastapi import FastAPI

from app.api.v1.routers.stations import router as stations_router

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.db.session import AsyncSessionLocal
from app.services.nextbike_client import fetch_nextbike_data
from app.services.data_import import extract_stations_from_nextbike, save_nextbike_stations


# Logger für den Scheduler
logger = logging.getLogger("scheduler")


app = FastAPI(
    title="Backend API",
    description="Minimal FastAPI application for the backend service.",
    version="0.1.0",
)


@app.get("/", tags=["root"])
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}", tags=["items"])
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}


# Router registrieren
app.include_router(stations_router, prefix="/api/v1/stations")


# Scheduler-Instanz erstellen
scheduler = AsyncIOScheduler()


# Job-Funktion für automatische Imports
async def scheduled_nextbike_import():
    logger.info("Scheduled Nextbike Import STARTED")
    async with AsyncSessionLocal() as db:
        raw = await fetch_nextbike_data()
        stations = extract_stations_from_nextbike(raw)
        await save_nextbike_stations(stations, db)
    logger.info(f"Scheduled Nextbike Import DONE – imported {len(stations)} stations")


# FastAPI Startup → Scheduler starten
@app.on_event("startup")
async def startup_event():
    scheduler.add_job(
        scheduled_nextbike_import,
        IntervalTrigger(hours=3),     # alle 3 Stunden
        id="nextbike_import_job",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler gestartet (Job: nextbike_import_job alle 3h)")


# FastAPI Shutdown → Scheduler stoppen
@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Scheduler wird gestoppt")
    scheduler.shutdown()