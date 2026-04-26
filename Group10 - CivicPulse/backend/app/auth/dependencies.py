from fastapi import Depends, HTTPException, status
from app.auth.jwt_handler import get_current_user

def require_role(required_role: str):
    def role_checker(current_user: dict = Depends(get_current_user)):
        if current_user["role"] != required_role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not Authorized")
        
        return current_user
    return role_checker