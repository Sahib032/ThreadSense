from fastapi import APIRouter, HTTPException, Depends
from app.database import wardrobes_collection
from app.model import ClothingItem, WardrobeUpdate
from app.auth import get_current_user
from bson import ObjectId
import shutil
import os
from datetime import datetime
from fastapi import UploadFile, File, Form, Depends


router = APIRouter(prefix="/wardrobe", tags=["wardrobe"])

def init_user_wardrobe(user_id: str):
    # Default members with empty items
    default_members = ["men", "women", "boy", "girl", "babyboy", "babygirl"]
    for member in default_members:
        existing = wardrobes_collection.find_one({"user_id": user_id, "member": member})
        if not existing:
            wardrobes_collection.insert_one({
                "user_id": user_id,
                "member": member,
                "items": []
            })

@router.get("/{member}")
async def get_wardrobe(member: str, user=Depends(get_current_user)):
    user_id = str(user["_id"])
    init_user_wardrobe(user_id)
    doc = wardrobes_collection.find_one({"user_id": user_id, "member": member})
    if not doc:
        return {"items": []}
    return {"items": doc.get("items", [])}

@router.post("/{member}/item")
async def add_item(member: str, item: ClothingItem, user=Depends(get_current_user)):
    user_id = user["_id"] if isinstance(user, dict) else ObjectId(user["_id"])
    member = member.lower().strip()
    new_item = item.dict()
    new_item["id"] = str(ObjectId())
    
    print("ADDING ITEM:", new_item, "FOR:", member)
    print("User:",user_id, "Member:", member)
    # FORCE ENSURE DOCUMENT EXISTS
    wardrobes_collection.update_one(
        {"user_id": user_id, "member": member},
        {"$setOnInsert": {"items": []}},
        upsert=True
    )
    result = wardrobes_collection.update_one(
        {"user_id": user_id, "member": member},
        {"$push": {"items": new_item}},
        # upsert=True
    )
    # print("DB UPDATE RESULT:", result.raw_result)
    print("DB UPDATE RESULT-> matched : ", result.matched_count,"Modified :", result.modified_count)
    return {"message": "Item added", "item": new_item}

@router.delete("/{member}/item/{item_id}")
async def delete_item(member: str, item_id: str, user=Depends(get_current_user)):
    user_id = str(user["_id"])
    result = wardrobes_collection.update_one(
        {"user_id": user_id, "member": member},
        {"$pull": {"items": {"id": item_id}}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"message": "Item deleted"}

# Create upload directory if not exists
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/{member}/item-with-image")
async def add_item_with_image(
    member: str,
    name: str = Form(...),
    season: str = Form(...),
    occasion: str = Form(...),
    type: str = Form(...),
    image: UploadFile = File(...),
    user=Depends(get_current_user)
):
    user_id = str(user["_id"])
    member = member.lower().strip()
    
    # Save image file
    ext = os.path.splitext(image.filename)[1]
    unique_name = f"{datetime.now().timestamp()}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)
    
    # Construct image URL (will be served by static route)
    image_url = f"/uploads/{unique_name}"
    
    new_item = {
        "id": str(ObjectId()),
        "name": name,
        "image": image_url,
        "season": season,
        "occasion": occasion,
        "type": type
    }
    
    # Ensure document exists
    wardrobes_collection.update_one(
        {"user_id": user_id, "member": member},
        {"$setOnInsert": {"items": []}},
        upsert=True
    )
    result = wardrobes_collection.update_one(
        {"user_id": user_id, "member": member},
        {"$push": {"items": new_item}}
    )
    return {"message": "Item added", "item": new_item}