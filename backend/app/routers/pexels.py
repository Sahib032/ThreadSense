import os
import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/pexels", tags=["pexels"])

PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")
PEXELS_URL = "https://api.pexels.com/v1/search"

class SearchRequest(BaseModel):
    query: str

def get_pexels_images(query: str):

    headers = {
        "Authorization": PEXELS_API_KEY
    }

    params = {
        "query": query,
        "per_page": 8,
        "orientation": "portrait",
        "size": "medium"
    }

    response = requests.get(
        PEXELS_URL,
        headers=headers,
        params=params
    )

    if response.status_code != 200:
        return []

    data = response.json()

    photos = [
        {
            "id": p["id"],
            "src": p["src"]["medium"],
            "alt": p["alt"]
        }
        for p in data.get("photos", [])
    ]

    return photos


@router.post("/search")
async def search_pexels(request: SearchRequest):
    if not PEXELS_API_KEY:
        raise HTTPException(500, "Pexels API key missing")
    
    headers = {"Authorization": PEXELS_API_KEY}
    params = {
        "query": request.query,
        "per_page": 8,
        "orientation": "portrait",
        "size": "medium"
    }
    
    response = requests.get(PEXELS_URL, headers=headers, params=params)
    
    if response.status_code != 200:
        raise HTTPException(400, "Failed to fetch images from Pexels")
    
    data = response.json()
    photos = [{"id": p["id"], "src": p["src"]["medium"], "alt": p["alt"]} for p in data.get("photos", [])]
    
    return {"photos": photos}