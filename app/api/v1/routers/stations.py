from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.db.models import Station
from app.services.nextbike_client import fetch_nextbike_data
from app.services.data_import import extract_stations_from_nextbike, save_nextbike_stations

from app.api.v1.schemas.station import StationBase


router = APIRouter()


# -----------------------------------------------------------
# Manuelles Importieren der Nextbike-Daten
# -----------------------------------------------------------
@router.get("/import/nextbike", tags=["stations"])
async def import_nextbike_stations(db: AsyncSession = Depends(get_db)):
    raw = await fetch_nextbike_data()
    stations = extract_stations_from_nextbike(raw)
    await save_nextbike_stations(stations, db)
    return {"status": "ok", "imported": len(stations)}


# -----------------------------------------------------------
# Alle Stationen abrufen (für das Frontend)
# -----------------------------------------------------------
@router.get("/", response_model=list[StationBase], tags=["stations"])
async def get_stations(
    limit: int = Query(100, ge=1, le=5000),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Station).limit(limit).offset(offset)
    )
    return result.scalars().all()
