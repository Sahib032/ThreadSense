from fastapi import APIRouter, HTTPException, Depends
from app.database import users_collection, wardrobes_collection
from app.auth import get_current_user
from bson import ObjectId

router = APIRouter(prefix="/admin", tags=["admin"])

def require_admin(user):
    if not user.get("is_admin", False):
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return user

@router.get("/users")
async def list_users(user=Depends(get_current_user)):
    require_admin(user)
    users = list(users_collection.find({}, {"hashed_password": 0}))
    for u in users:
        u["id"] = str(u["_id"])
    return users

@router.put("/user/{user_id}/role")
async def set_admin(user_id: str, is_admin: bool, user=Depends(get_current_user)):
    require_admin(user)
    result = users_collection.update_one({"_id": ObjectId(user_id)}, {"$set": {"is_admin": is_admin}})
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "Role updated"}

@router.get("/wardrobe/{user_id}/{member}")
async def get_wardrobe_admin(user_id: str, member: str, user=Depends(get_current_user)):
    require_admin(user)
    doc = wardrobes_collection.find_one({"user_id": user_id, "member": member})
    return {"items": doc.get("items", []) if doc else []}

@router.post("/wardrobe/{user_id}/{member}/item")
async def add_item_admin(user_id: str, member: str, item: dict, user=Depends(get_current_user)):
    require_admin(user)
    new_item = item
    new_item["id"] = str(ObjectId())
    wardrobes_collection.update_one(
        {"user_id": user_id, "member": member},
        {"$push": {"items": new_item}},
        upsert=True
    )
    return {"message": "Item added"}

@router.delete("/wardrobe/{user_id}/{member}/item/{item_id}")
async def delete_item_admin(user_id: str, member: str, item_id: str, user=Depends(get_current_user)):
    require_admin(user)
    wardrobes_collection.update_one(
        {"user_id": user_id, "member": member},
        {"$pull": {"items": {"id": item_id}}}
    )
    return {"message": "Item deleted"}