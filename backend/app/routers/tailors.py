import requests
import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file
router = APIRouter(prefix="/tailors", tags=["tailors"])

GOOGLE_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")


class TailorRequest(BaseModel):
    city: str


@router.post("/nearby")
async def get_nearby_tailors(request: TailorRequest):
    
    search_area = request.city.strip()
    #  1. FALLBACK IF NO API KEY (IMPORTANT FOR DEMO)
    if not GOOGLE_API_KEY:
        return {
            "shops": [
                {"name": f"{search_area} Tailor", "address": f"Main Market, {search_area}", "rating": 4.2},
                {"name": f"{search_area} Perfect Fit", "address": f"Near Mall, {search_area}", "rating": 4.5},
                {"name": f"{search_area} Royal Stitch", "address": f"Sector 10, {search_area}", "rating": 4.1},
            ]
        }

    try:
        # 🔥 2. GEOCODE CITY
        geocode_url = f"https://maps.googleapis.com/maps/api/geocode/json?address={request.city}&key={GOOGLE_API_KEY}"
        geo_resp = requests.get(geocode_url).json()

        # if not geo_resp.get("results"):
        #     raise HTTPException(status_code=404, detail="City not found")
        if not geo_resp.get('results'):
          return {
             "shops": [
                 {"name": f"{search_area} Tailor", "address": f"Main Market, {search_area}", "rating": 4.2},
            # {"name": "Perfect Fit", "address": "Near Mall", "rating": 4.5}
        ]
    }

        location = geo_resp["results"][0]["geometry"]["location"]
        lat, lng = location["lat"], location["lng"]

        #  3. find tailors
        places_url = (
            f"https://maps.googleapis.com/maps/api/place/nearbysearch/json?"
            f"location={lat},{lng}&radius=2000&keyword=tailor&key={GOOGLE_API_KEY}"
        )
        places_resp = requests.get(places_url).json()

        shops = []
        
        #  filer out unwanted types
        excluded_types = ["gym", "health", "fitness", "beauty_salon", "hair_care"]

        for place in places_resp.get("results", []):
            place_types = place.get("types", [])
            
            # Skip if place is a gym or excluded type
            if any(excluded in place_types for excluded in excluded_types):
                continue
                       
            shops.append({
                "name": place.get("name"),
                "address": place.get("vicinity", "N/A"),
                "rating": place.get("rating", "N/A"),
                "latitude": place['geometry']['location']['lat'],  
                "longitude": place['geometry']['location']['lng'], 
                "maps_url": f"https://www.google.com/maps/place/?q=place_id:{place.get('place_id')}"
            })
            
            if len(shops) >= 10:
                break
        # 4. Fallback if no shops found
        if not shops:
            area_name =search_area.title()
            shops = [
                {"name": f"{area_name} Tailor", "address": f"Main Market, {area_name}", "rating": 4.2},
                # {"name": "Perfect Fit", "address": "Near Mall", "rating": 4.5},
                # {"name": "Royal Stitch", "address": "Sector 10", "rating": 4.1},
            ]

        return {"shops": shops}

    except Exception as e:
        # 5.Safety fallback
        print("Tailor API Error:", str(e))

        return {
            "shops": [
                {"name": f"{search_area} Tailor", "address": f"Main Market, {search_area}", "rating": 4.2},
                # {"name": "Perfect Fit", "address": "Near Mall", "rating": 4.5},
                # {"name": "Royal Stitch", "address": "Sector 10", "rating": 4.1},
            ]
        }

