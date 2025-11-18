import logging
from datetime import datetime
from typing import List, Dict

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import Station, StationSnapshot

logger = logging.getLogger("importer")


def extract_stations_from_nextbike(nextbike_json: dict) -> List[Dict]:
    stations_out = []

    countries = nextbike_json.get("countries", [])
    for country in countries:
        for city in country.get("cities", []):
            provider_id = city.get("uid")

            for place in city.get("places", []):
                station = {
                    "external_id": place.get("uid"),
                    "name": place.get("name"),
                    "lat": place.get("lat"),
                    "lon": place.get("lng"),
                    "provider_id": provider_id,
                    "capacity": place.get("bike_racks"),
                    "bikes_available": place.get("bikes"),
                    "timestamp": datetime.utcnow(),
                }
                stations_out.append(station)

    return stations_out


async def save_nextbike_stations(stations, db: AsyncSession):
    try:
        for data in stations:
            result = await db.execute(
                select(Station).where(Station.external_id == data["external_id"])
            )
            existing_station = result.scalars().first()

            if existing_station:
                existing_station.name = data["name"]
                existing_station.lat = data["lat"]
                existing_station.lon = data["lon"]
                existing_station.capacity = data["capacity"]
                existing_station.provider_id = data["provider_id"]
                station_obj = existing_station
            else:
                station_obj = Station(
                    external_id=data["external_id"],
                    name=data["name"],
                    lat=data["lat"],
                    lon=data["lon"],
                    capacity=data["capacity"],
                    provider_id=data["provider_id"],
                )
                db.add(station_obj)

            snapshot = StationSnapshot(
                station=station_obj,
                timestamp=data["timestamp"],
                num_bikes_available=data["bikes_available"],
            )
            db.add(snapshot)

        await db.commit()

    except Exception as e:
        logger.error(f"Fehler beim Speichern der Stationen: {e}")
        await db.rollback()
        raise RuntimeError("DB-Fehler beim Speichern der Stationen")
