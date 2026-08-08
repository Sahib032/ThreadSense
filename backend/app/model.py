from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserInDB(BaseModel):
    _id: str
    name: str
    email: str
    hashed_password: str
    is_admin: bool = False
    created_at: datetime

class UserOut(BaseModel):
    id: str
    name: str
    email: str
    is_admin: bool

class ClothingItem(BaseModel):
    id: str
    name: str
    image: str
    season: str
    occasion: str
    type: str

class WardrobeUpdate(BaseModel):
    member: str
    items: List[ClothingItem]

class Token(BaseModel):
    access_token: str
    token_type: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# ================= ML FUNCTION =================
def predict_cloth(temp: float, humidity: float, occasion: str) -> str:
    """
    Simple ML-like logic (rule-based for now)
    """

    # Temperature based
    if temp > 35:
        cloth = "Ultra Light Cotton"
    elif temp > 30:
        cloth = "Cotton"
    elif temp < 10:
        cloth = "Heavy Woolen"
    elif temp < 15:
        cloth = "Light Woolen"
    else:
        cloth = "Casual Wear"

    # Occasion modifier
    if occasion.lower() == "party":
        cloth += " + Stylish Outfit"
    elif occasion.lower() == "office":
        cloth += " + Formal Wear"

    return cloth