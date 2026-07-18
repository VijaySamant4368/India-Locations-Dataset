import json
import os
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
from geopy.geocoders import Photon
import logging


INPUT_FILE = 'india_locations.json'
OUTPUT_FILE = 'india_locations_with_coords.json'


#Photon uses funny search, aka, not exact spelling (Which is a BIG headache in Romanized Hindi)
USE_PHOTON = True


logging.getLogger("geopy").setLevel(logging.CRITICAL)
if USE_PHOTON:
    geolocator = Photon(user_agent="india_admin_geocoder", timeout=15)
    geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1)
else:
    geolocator = Nominatim(user_agent="india_admin_geocoder")
    geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1.1)

def save_progress(data):
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def fetch_coords_with_fallbacks(queries):
    """Attempts a list of queries in order until one succeeds."""
    for query in queries:
        print(f"  Trying: {query}")
        try:
            location = geocode(query, exactly_one=True)
            if location:
                print("    -> Found!")
                return {
                    "lat": location.latitude,
                    "lon": location.longitude,
                    "boundingbox": location.raw.get("properties", {}).get("extent") if USE_PHOTON else location.raw.get("boundingbox"),
                    "source": "PHOTON" if USE_PHOTON else "Nominatim"
                }

        except Exception as e:
            print(f"    -> Error fetching {query}: {e}")
            
    print("    -> Not found after all attempts.")
    return None

def main():
    if os.path.exists(OUTPUT_FILE):
        print(f"Loading existing progress from {OUTPUT_FILE}...")
        with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        print(f"Initializing {OUTPUT_FILE} from {INPUT_FILE}...")
        with open(INPUT_FILE, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        data = []
        for state in raw_data:
            new_state = {"state": state["state"], "coords": None, "districts": []}
            for dist in state.get("districts", []):
                new_dist = {"name": dist["name"], "coords": None, "sub_districts": []}
                for sub in dist.get("sub_districts", []):
                    new_dist["sub_districts"].append({"name": sub, "coords": None})
                new_state["districts"].append(new_dist)
            data.append(new_state)
        save_progress(data)

    for state in data:
        state_name = state["state"]
        
        # Fetch State
        if not state.get("coords"):
            print(f"\nFetching State: {state_name}")
            state["coords"] = fetch_coords_with_fallbacks([f"{state_name}, India"])
            save_progress(data)

        for dist in state.get("districts", []):
            dist_name = dist["name"]
            
            # Fetch District
            if not dist.get("coords"):
                print(f"\nFetching District: {dist_name}")
                
                # Clean up pluralization issues common in OSM (e.g. Nicobars -> Nicobar) (IT DID WORK for THIS EXAMPLE)
                clean_dist = dist_name.replace("s", "") if dist_name.endswith("s") else dist_name

                queries = [
                    f"{dist_name} district, {state_name}, India",
                    f"{dist_name}, {state_name}, India",
                    f"{clean_dist} district, {state_name}, India",
                    f"{clean_dist}, {state_name}, India"
                ]
                dist["coords"] = fetch_coords_with_fallbacks(queries)
                save_progress(data)

            for sub in dist.get("sub_districts", []):
                sub_name = sub["name"]
                
                # Fetch Sub-district
                if not sub.get("coords"):
                    print(f"\nFetching Sub-district: {sub_name}")
                    queries = [
                        f"{sub_name}, {dist_name} district, {state_name}, India",
                        f"{sub_name}, {dist_name}, {state_name}, India",
                        f"{sub_name}, {state_name}, India",
                        f"{sub_name}, India"
                    ]
                    sub["coords"] = fetch_coords_with_fallbacks(queries)
                    save_progress(data)

    print("\nData collection complete.")

if __name__ == "__main__":
    main()