import httpx


def search_businesses(niche: str, location: str, limit: int = 20) -> list[dict]:
    niche = niche.strip()
    location = location.strip()
    niche_lower = niche.lower()
    print(f"[OSM] Searching for niche='{niche}' location='{location}'")

    tag_map = {
        'dental': 'amenity=dentist',
        'dentist': 'amenity=dentist',
        'clinic': 'amenity=clinic',
        'hospital': 'amenity=hospital',
        'doctor': 'amenity=doctors',
        'pharmacy': 'amenity=pharmacy',
        'restaurant': 'amenity=restaurant',
        'cafe': 'amenity=cafe',
        'gym': 'leisure=fitness_centre',
        'fitness': 'leisure=fitness_centre',
        'salon': 'shop=hairdresser',
        'hair': 'shop=hairdresser',
        'beauty': 'shop=beauty',
        'spa': 'leisure=spa',
        'bakery': 'shop=bakery',
        'hotel': 'tourism=hotel',
        'school': 'amenity=school',
        'bank': 'amenity=bank',
    }

    osm_tag = next((tag for k, tag in tag_map.items() if k in niche_lower), None)
    print(f"[OSM] Tag matched: {osm_tag}")

    bbox = get_location_bbox(location)
    print(f"[OSM] Bbox: {bbox}")

    if not bbox:
        print(f"[OSM] Could not find location: {location}")
        return []

    south, west, north, east = bbox

    if osm_tag:
        key, value = osm_tag.split('=')
        query = f'[out:json][timeout:25];(node["{key}"="{value}"]({south},{west},{north},{east});way["{key}"="{value}"]({south},{west},{north},{east}););out body {limit};'
    else:
        query = f'[out:json][timeout:25];(node["name"~"{niche}",i]({south},{west},{north},{east}););out body {limit};'

    print(f"[OSM] Running Overpass query...")
    try:
        with httpx.Client(timeout=30) as client:
            resp = client.post(
                'https://overpass-api.de/api/interpreter',
                data={'data': query},
                headers={'User-Agent': 'Flowtern-AgencyOS/1.0'},
            )
            resp.raise_for_status()
            data = resp.json()
            print(f"[OSM] Raw elements returned: {len(data.get('elements', []))}")
    except Exception as e:
        print(f"[OSM] Overpass API error: {e}")
        return []

    results = []
    for el in data.get('elements', [])[:limit]:
        tags = el.get('tags', {})
        name = tags.get('name')
        if not name:
            continue
        website = tags.get('website') or tags.get('contact:website')
        phone = tags.get('phone') or tags.get('contact:phone')
        address = ', '.join(filter(None, [
            tags.get('addr:housenumber', ''),
            tags.get('addr:street', ''),
            tags.get('addr:city', ''),
            location,
        ]))
        results.append({
            'google_place_id': f"osm_{el.get('type')}_{el.get('id')}",
            'name': name,
            'address': address,
            'phone': phone,
            'website': website,
            'rating': None,
            'review_count': None,
            'has_website': bool(website),
        })

    print(f"[OSM] Returning {len(results)} results")
    return results


def get_location_bbox(location: str):
    try:
        with httpx.Client(timeout=15) as client:
            resp = client.get(
                'https://nominatim.openstreetmap.org/search',
                params={'q': location, 'format': 'json', 'limit': 1},
                headers={'User-Agent': 'Flowtern-AgencyOS/1.0'},
            )
            resp.raise_for_status()
            results = resp.json()
            if results:
                bb = results[0].get('boundingbox', [])
                if len(bb) == 4:
                    return float(bb[0]), float(bb[2]), float(bb[1]), float(bb[3])
    except Exception as e:
        print(f"[OSM] Nominatim error: {e}")
    return None
