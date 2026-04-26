from fastapi import APIRouter, HTTPException, status
from datetime import datetime, timezone
from app.database import users_collection
from app.auth.password_utils import hash_password, verify_password
from app.auth.jwt_handler import create_access_token

router = APIRouter()

@router.post("/register")
def register(user: dict):
    if users_collection.find_one({"username": user["username"]}):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken")

    new_user = {
        "username": user["username"],
        "email": user["email"],
        "hashed_password": hash_password(user["password"]),
        "role": "citizen",
        "department": "",
        "created_at": datetime.now(timezone.utc)
    }

    users_collection.insert_one(new_user)

    return {"message": "User registered successfully!"}

@router.post("/login")
def login(user: dict):
    db_user = users_collection.find_one({"username": user["username"]})

    if not db_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid username or the user does not exist")
    
    if not verify_password(user["password"], db_user["hashed_password"]):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Incorrect password")

    token = create_access_token({
        "sub": db_user["username"],
        "role": db_user["role"],
        "department": db_user["department"]
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }