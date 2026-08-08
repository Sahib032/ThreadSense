from pydantic import BaseModel
from typing import Optional

class SuggestRequest(BaseModel):
    city: str
    occasion: str
    category: str

class ClothingItem(BaseModel):
    id:Optional[str] = None
    name: str
    category: Optional[str]=None
    season:str
    occasion:str
    type: str
    image: Optional[str] = None


class SuggestResponse(BaseModel):
    city: str
    temperature: float
    humidity: int
    occasion: str
    category: str
    season: str
    suggestion: str
    clothing_options: list[str]
    wardrobe_advice: str
    style_tip: str
    tailor: str
    image_prompt: str


# class Cloth(BaseModel):
#     name: str
#     category: str
#     type: str
#     image: str   
