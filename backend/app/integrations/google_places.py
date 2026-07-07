import httpx
from app.core.config import settings

BASE_URL = "https://maps.googleapis.com/maps/api/place"


def search_businesses(niche: str, location: str, radius_meters: int = 20000, max_results: int = 60) -> list[dict]:
    if not settings.GOOGLE_PLACES_API_KEY:
        raise ValueError("GOOGLE_PLACES_API_KEY not set in .env")

    results = []
    params = {
        "query": f"{niche} in {location}",
        "radius": radius_meters,
        "key": settings.GOOGLE_PLACES_API_KEY,
    }

    with httpx.Client(timeout=30) as client:
        while len(results) < max_results:
            resp = client.get(f"{BASE_URL}/textsearch/json", params=params)
            resp.raise_for_status()
            data = resp.json()

            for place in data.get("results", []):
                results.append({
                    "google_place_id": place.get("place_id"),
                    "name": place.get("name"),
                    "address": place.get("formatted_address"),
                    "rating": place.get("rating"),
                    "review_count": place.get("user_ratings_total"),
                    "website": None,
                    "phone": None,
                    "has_website": False,
                })

            next_token = data.get("next_page_token")
            if not next_token or len(results) >= max_results:
                break
            params = {"pagetoken": next_token, "key": settings.GOOGLE_PLACES_API_KEY}
            import time; time.sleep(2)  # Google requires delay before next_page_token works

    # Enrich with place details (website + phone)
    enriched = []
    for place in results[:max_results]:
        try:
            detail = get_place_details(place["google_place_id"])
            place.update(detail)
        except Exception:
            pass
        enriched.append(place)

    return enriched


def get_place_details(place_id: str) -> dict:
    with httpx.Client(timeout=15) as client:
        resp = client.get(f"{BASE_URL}/details/json", params={
            "place_id": place_id,
            "fields": "website,formatted_phone_number",
            "key": settings.GOOGLE_PLACES_API_KEY,
        })
        resp.raise_for_status()
        result = resp.json().get("result", {})
        website = result.get("website")
        return {
            "website": website,
            "phone": result.get("formatted_phone_number"),
            "has_website": bool(website),
        }
