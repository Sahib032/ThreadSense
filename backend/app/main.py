from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException,Depends
from app.utils.weather import get_weather
from app.model import predict_cloth
from app.schema import SuggestRequest, SuggestResponse
# from backend.app.routers import tailors
# from .routers import tailors
from app.routers import auth_routers, wardrobe, admin, suggest, tailors
from fastapi.security import OAuth2PasswordBearer
app = FastAPI()
from fastapi.staticfiles import StaticFiles
import os
from app.routers import pexels

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
app.include_router(auth_routers.router)
app.include_router(wardrobe.router)
app.include_router(admin.router)
app.include_router(suggest.router)
app.include_router(tailors.router)
app.include_router(pexels.router)


# Ensure upload directory exists
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/")
def home():
    return {"message": "ThreadSense running 🚀"}


