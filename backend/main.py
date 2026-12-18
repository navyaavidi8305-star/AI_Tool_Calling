import time
from threading import Lock
from functools import lru_cache
from fastapi import HTTPException
import requests

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from tools.web_search_tool import web_search
from database.supabase_client import supabase

app = FastAPI(
    title="AI Tool Calling API",
    description="Web Search and Database Tool Calling",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Request model for Web Search
class ToolRequest(BaseModel):
    query: str


# Request model for Database Call
class RestaurantRequest(BaseModel):
    longitude: float
    latitude: float
    radius: int = Field(default=5000, gt=0, le=50000)
    minimum_rating: float = Field(default=4.3, ge=0, le=5)
    minimum_reviews: int = Field(default=5000, ge=0)


class LocationRequest(BaseModel):
    location: str


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Tool Calling API",
        "status": "running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "message": "FastAPI backend is working"
    }


# Tool 1: Web Search
@app.post("/api/web-search")
def web_search_endpoint(request: ToolRequest):
    if not request.query.strip():
        return {
            "status": "error",
            "message": "Query cannot be empty"
        }

    return web_search(request.query)


# Tool 2: Database Call
@app.post("/api/database-call")
def database_call(request: RestaurantRequest):

    try:
        response = supabase.rpc(
            "find_nearby_restaurants",
            {
                "user_longitude": request.longitude,
                "user_latitude": request.latitude,
                "search_radius_meters": request.radius,
                "minimum_rating": request.minimum_rating,
                "minimum_reviews": request.minimum_reviews
            }
        ).execute()

        return {
            "status": "success",
            "tool": "Database Call",
            "count": len(response.data),
            "results": response.data
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }



# ==========================================
# LOCATION GEOCODING
# ==========================================

geocode_lock = Lock()
last_geocode_request = 0.0


@lru_cache(maxsize=256)
def get_coordinates(location: str):

    global last_geocode_request

    # Respect Nominatim's one-request-per-second limit
    with geocode_lock:

        wait_time = 1.0 - (time.monotonic() - last_geocode_request)

        if wait_time > 0:
            time.sleep(wait_time)

        response = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={
                "q": location,
                "format": "jsonv2",
                "limit": 1
            },
            headers={
                "User-Agent": "ToolCallingRestaurantFinder/1.0 (student project)"
            },
            timeout=15
        )

        last_geocode_request = time.monotonic()

    response.raise_for_status()

    results = response.json()

    if not results:
        return None

    return {
        "latitude": float(results[0]["lat"]),
        "longitude": float(results[0]["lon"]),
        "display_name": results[0]["display_name"]
    }


@app.post("/api/geocode")
def geocode_location(request: LocationRequest):

    try:

        location = request.location.strip()

        if not location:
            raise HTTPException(
                status_code=400,
                detail="Please enter a location."
            )

        coordinates = get_coordinates(location)

        if coordinates is None:
            raise HTTPException(
                status_code=404,
                detail="Location not found. Please try another location."
            )

        return {
            "status": "success",
            "location": coordinates["display_name"],
            "latitude": coordinates["latitude"],
            "longitude": coordinates["longitude"]
        }

    except HTTPException:
        raise

    except requests.RequestException as error:

        raise HTTPException(
            status_code=502,
            detail=f"Location service error: {error}"
        )



@app.get("/api/database-schema")
def get_database_schema():

    try:

        response = supabase.rpc(
            "get_database_schema"
        ).execute()

        return {
            "status": "success",
            "tables": response.data
        }

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }

