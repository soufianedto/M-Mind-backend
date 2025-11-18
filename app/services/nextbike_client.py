import httpx
import logging

logger = logging.getLogger("nextbike")


NEXTBIKE_URL = "https://gbfs.nextbike.net/maps/gbfs/v2/nextbike_vrn/gbfs.json"


async def fetch_nextbike_data():
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(NEXTBIKE_URL)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as e:
        logger.error(f"Nextbike API Fehler: {e}")
        raise RuntimeError("Fehler beim Abrufen der Nextbike API")
