
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.utils.weather import get_weather
# from app.utils.ml_model import predict_cloth
from app.auth import get_current_user
import pandas as pd
import os
import random
from app.database import suggestions_collection
from app.database import wardrobes_collection
from app.auth import decode_token
from fastapi.security import OAuth2PasswordBearer
from app.routers.pexels import get_pexels_images

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)

def get_optional_user(token: str = Depends(oauth2_scheme)):
    if not token:
        return None
    payload = decode_token(token)
    if not payload:
        return None
    return payload
# Load CSV dataset
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
data_path = os.path.join(BASE_DIR, "data", "dataset.csv")
try:
    df = pd.read_csv(data_path)
except Exception as e:
    print("Dataset load error:", e)
    df = pd.DataFrame(columns=["occasion", "temperature", "cloth"])

router = APIRouter(prefix="/suggest", tags=["suggest"])

class SuggestRequest(BaseModel):
    city: str
    occasion: str
    category: str

@router.post("/")
async def suggest(data: SuggestRequest, user=Depends(get_current_user)):

    # Step 1: Get weather
    try:
        weather = get_weather(data.city)
        if "error" in weather:
            print("Weather error:", weather)
            weather = {"temp": 25, "humidity": 50}
    except Exception:
        weather = {"temp": 22, "humidity": 55}
    
    temp = weather["temp"]
    humidity = weather["humidity"]
    
    # Step 2: Detect season from temperature
    if temp > 30:
        season = "Summer"
    elif temp < 15:
        season = "Winter"
    else:
        season = "Moderate"
    
    print(f"📍 User: {user.get('email')}, City: {data.city}, Temp: {temp}°C, Season: {season}")
    print(f"📋 Occasion: {data.occasion}, Category: {data.category}")
    
    # Step 3: Get logged-in user's ID
    user_id = str(user["_id"])
    
    # Map category to member name
    category_map = {
        "men": "men",
        "women": "women", 
        "boys": "boy",
        "girls": "girl",
        "babyboy": "babyboy",   
        "babygirl": "babygirl"
    }
    
    member = category_map.get(data.category.lower(), "men")
    
    # Step 4: Search CURRENT USER's wardrobe by SEASON + OCCASION
    matching_items = []
    
    try:
        #  IMPORTANT: Filter by user_id AND member
        wardrobe = wardrobes_collection.find_one({
            "user_id": user_id,
            "member": member
        })
        
        print(f"🔍 Searching wardrobe for user_id={user_id}, member={member}")
        
        if wardrobe and wardrobe.get("items"):
            print(f"📦 Found wardrobe with {len(wardrobe.get('items', []))} items")
            
            for item in wardrobe.get("items", []):
                item_season = item.get("season", "")
                item_occasion = item.get("occasion", "")
                
                # Case-insensitive match
                if (item_season.lower() == season.lower() and 
                    item_occasion.lower() == data.occasion.lower()):
                    matching_items.append(item)
                    print(f" Match: {item.get('name')} (Season={item_season}, Occasion={item_occasion})")
            
            print(f"Total {len(matching_items)} item(s) matched")
        else:
            print(f" No wardrobe found for user_id={user_id}, member={member}")
            
    except Exception as e:
        print("Wardrobe fetch error:", e)
    
    # Step 5: Clothing options based on temperature
    # Step 5: Clothing options based on category AND temperature
    category_lower = data.category.lower()

    # Baby Boy specific options
    if category_lower in ["babyboy", "babies"]:
        if temp > 30:
            options = ["Cotton Onesie", "Romper", "Short Sleeve Bodysuit", "Cotton Shorts", "Sun Hat"]
        elif temp < 15:
            options = ["Warm Onesie", "Baby Sweater", "Footed Pajama", "Winter Bodysuit", "Baby Jacket"]
        else:
            options = ["Long Sleeve Onesie", "Baby Pants", "Cotton Romper", "Light Sweater", "Baby Bodysuit"]

    # Baby Girl specific options (can be same as baby boy but pink/cute variations)
    elif category_lower in ["babygirl"]:
        if temp > 30:
            options = ["Pink Cotton Onesie", "Floral Romper", "Cute Bodysuit", "Cotton Dress", "Sun Hat with Bow"]
        elif temp < 15:
            options = ["Pink Warm Onesie", "Baby Girl Sweater", "Cute Footed Pajama", "Winter Dress", "Pink Baby Jacket"]
        else:
            options = ["Long Sleeve Pink Onesie", "Cute Baby Pants", "Floral Romper", "Light Pink Sweater", "Baby Dress"]

    # Men/Women/Boys/Girls options
    elif category_lower in ["men", "boys"]:
        if temp > 30:
            options = ["Cotton T-shirt", "Linen Shirt", "Shorts", "Light Jeans", "Sleeveless tops"]
        elif temp < 15:
            options = ["Jacket", "Sweater", "Hoodie", "Woolen pants", "Thermal wear"]
        else:
            options = ["Full sleeve shirt", "Jeans", "Light jacket", "Kurti", "Casual wear"]

    elif category_lower in ["women", "girls"]:
        if temp > 30:
            options = ["Cotton Dress", "Linen Top", "Summer Skirt", "Light Blouse", "Sleeveless Dress"]
        elif temp < 15:
            options = ["Woolen Coat", "Sweater Dress", "Thermal Leggings", "Winter Jacket", "Warm Scarf"]
        else:
            options = ["Casual Dress", "Jeans with Top", "Light Jacket", "Kurta", "Comfortable Wear"]

    else:
        # Default fallback
        if temp > 30:
            options = ["Cotton T-shirt", "Linen Shirt", "Shorts", "Light Jeans", "Sleeveless tops"]
        elif temp < 15:
            options = ["Jacket", "Sweater", "Hoodie", "Woolen pants", "Thermal wear"]
        else:
            options = ["Full sleeve shirt", "Jeans", "Light jacket", "Kurti", "Casual wear"]
    
    # Step 6: Style tips
    tip_map = {
        "party": "Add accessories and stylish footwear",
        "office": "Keep it formal and neat"
    }
    tip = tip_map.get(data.occasion.lower(), "Stay comfortable and relaxed")
    
    wardrobe_advice = "Use light clothes from your wardrobe" if temp > 30 else "Consider buying warm clothes" if temp < 15 else "Use or buy based on comfort"
    
    if matching_items:
        outfit_names = [item.get("name", "") for item in matching_items]
        outfit_text = ", ".join(outfit_names)
    else:
        outfit_text = ", ".join(options[:3])

    gender_model = "male"
    if data.category.lower() in ["women", "girls"]:
        gender_model = "female"

    style_map = {
        "party": "luxury modern party fashion",
        "office": "professional elegant office wear",
        "casual": "minimal casual streetwear"
    }
    style_text = style_map.get(
        data.occasion.lower(),
        "modern stylish fashion"
    )

    # Create wardrobe-based AI image prompt
   
    image_prompt = f"{gender_model} wearing {outfit_text}"

    return {
        "city": data.city,
        "temperature": temp,
        "humidity": humidity,
        "occasion": data.occasion,
        "category": data.category,
        "season": season,
        "suggestions": matching_items,
        "clothing_options": options,
        "wardrobe_advice": wardrobe_advice,
        "style_tip": tip,
        "image_prompt": image_prompt
    }

@router.post("/styling-report")
async def styling_report(data: SuggestRequest):
    weather = get_weather(data.city)
    if "error" in weather:
        raise HTTPException(status_code=400, detail=weather["error"])
    temp = weather["temp"]
    humidity = weather["humidity"]
    
    filtered = df[
        (df['occasion'].str.lower() == data.occasion.lower()) &
        (df['temperature'].between(temp - 5, temp + 5))
    ]
    
    if filtered.empty:
        filtered = df[df['occasion'].str.lower() == data.occasion.lower()]
    
    if filtered.empty:
        cloth_options = ["Cotton T-shirt", "Jeans", "Shirt", "Jacket", "Sweater"]
    else:
        cloth_options = filtered['cloth'].unique().tolist()
    
    suggested_cloth = random.choice(cloth_options)
    
    if temp > 30:
        season = "Summer"
        color_palette = "Pastels, whites, light blues"
        fabric = "Cotton, Linen, Rayon"
    elif temp < 15:
        season = "Winter"
        color_palette = "Deep reds, navy, charcoal"
        fabric = "Wool, Fleece, Denim"
    else:
        season = "Moderate"
        color_palette = "Earth tones, olive, beige"
        fabric = "Cotton blend, Light wool"
    
    occ = data.occasion.lower()
    
    category = data.category.lower()
    if category == "men":
        accessories = {
            "party": "Watch, Sunglasses, Leather Belt",
            "office": "Leather Watch, Laptop Bag",
            "casual": "Cap, Sunglasses"
        }.get(occ, "Minimal Accessories")
    elif category == "women":
        accessories = {
            "party": "Jewelry, Handbag, Heels",
            "office": "Tote Bag, Watch",
            "casual": "Crossbody Bag, Cap"
        }.get(occ, "Minimal Accessories")
    elif category == "boys":
        accessories = {
            "party": "Cap, Sneakers",
            "office": "School Bag, Watch",
            "casual": "Cap, Sunglasses"
        }.get(occ, "Minimal Accessories")
    elif category == "girls":
        accessories = {
            "party": "Hairband, Mini Handbag",
            "office": "School Bag, Watch",
            "casual": "Hair Clip, Cap"
        }.get(occ, "Minimal Accessories")
    elif category == "babyboy":
      accessories = {
        "party": "Cute Cap, Tiny Bow Tie",
        "office": "Baby Bag",
        "casual": "Soft Cotton Hat"
    }.get(occ, "Minimal Accessories")
    elif category == "babygirl":
      accessories = {
        "party": "Cute Hairband, Soft Shoes",
        "office": "Baby Bag with Bow",
        "casual": "Pink Soft Hat"
    }.get(occ, "Minimal Accessories")
    else:
        accessories = "Minimal Accessories"
    
    if category == "men":
        footwear = {
            "party": "Loafers or Boots",
            "office": "Oxfords",
            "casual": "Sneakers"
        }.get(occ, "Comfortable Shoes")
    elif category == "women":
        footwear = {
            "party": "Heels",
            "office": "Pumps or Flats",
            "casual": "Sneakers or Sandals"
        }.get(occ, "Comfortable Shoes")
    elif category == "boys":
        footwear = {
            "party": "Sneakers",
            "office": "School Shoes",
            "casual": "Sports Shoes"
        }.get(occ, "Comfortable Shoes")
    elif category == "girls":
        footwear = {
            "party": "Cute Flats",
            "office": "School Shoes",
            "casual": "Sneakers or Sandals"
        }.get(occ, "Comfortable Shoes")
    elif category == "babyboy":
       footwear = {
        "party": "Soft Baby Booties",
        "office": "Soft Cotton Shoes",
        "casual": "Baby Sneakers"
    }.get(occ, "Comfortable Shoes")
    elif category == "babygirl":
       footwear = {
        "party": "Pink Baby Booties",
        "office": "Soft Pink Shoes",
        "casual": "Baby Pink Sneakers"
    }.get(occ, "Comfortable Shoes")
    else:
        footwear = "Comfortable Shoes"
    
    image_prompt = f"{data.category} stylish {occ} fashion outfit"

    pexels_result = get_pexels_images(image_prompt)

    if pexels_result and len(pexels_result) > 0:
        image_url = pexels_result[0]["src"]
    else:
        image_url = (
            "https://via.placeholder.com/600x400"
            "?text=Fashion+Outfit"
        )

    report = f"""
    <div class="styling-report">
        <h3>📋 Styling Report for {data.category}</h3>
        <p><strong>Weather:</strong> {temp}°C, {humidity}% humidity – {season}</p>
        <p><strong>Suggested outfit:</strong> {suggested_cloth}</p>
        <h4>🎨 Color Palette</h4>
        <p>{color_palette}</p>
        <h4>🧵 Fabric Recommendation</h4>
        <p>{fabric}</p>
        <h4>👡 Footwear</h4>
        <p>{footwear}</p>
        <h4>💍 Accessories</h4>
        <p>{accessories}</p>
        <h4>🖼️ Outfit Inspiration</h4>
        <img src="{image_url}" alt="Outfit inspiration" style="max-width:100%; border-radius:12px;margin-top:10px;">
    </div>
    """
    return {"report": report}