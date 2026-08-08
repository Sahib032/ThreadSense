from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import datetime
from app.database import users_collection
from app.model import UserCreate, UserOut, Token, LoginRequest
from app.auth import get_password_hash, verify_password, create_access_token, decode_token
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# help to reset password to a new one
class ResetPasswordRequest(BaseModel):
    email: str
    new_password: str

@router.post("/signup", response_model=UserOut)
async def signup(user: UserCreate):
    # Check if user exists
    existing = users_collection.find_one({"email": user.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed = get_password_hash(user.password)
    new_user = {
        "name": user.name,
        "email": user.email,
        "hashed_password": hashed,
        "is_admin": False,
        "created_at": datetime.utcnow()
    }
    result = users_collection.insert_one(new_user)
    return UserOut(
        id=str(result.inserted_id),
        name=user.name,
        email=user.email,
        is_admin=False
    )

@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = users_collection.find_one({"email": form_data.username})
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": user["email"], "is_admin": user.get("is_admin", False)})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/reset-password")
async def reset_password(data: ResetPasswordRequest):
    user = users_collection.find_one({"email": data.email})

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    hashed = get_password_hash(data.new_password)

    users_collection.update_one(
        {"email": data.email},
        {"$set": {"hashed_password": hashed}}
    )

    return {"message": "Password updated successfully"}

def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    email = payload.get("sub")
    user = users_collection.find_one({"email": email})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user
