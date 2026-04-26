# backend/app/routes/admin_routes.py
#
# Admin-only endpoints:
#   GET  /admin/users           — list all users (paginated)
#   POST /admin/users           — create a new user with any role (admin, authority, citizen)
#
# Both endpoints require role=admin in the JWT.

from fastapi import APIRouter, HTTPException, Depends, status
from datetime import datetime, timezone
from app.database import users_collection
from app.auth.jwt_handler import get_current_user
from app.auth.password_utils import hash_password

router = APIRouter(prefix="/admin", tags=["Admin"])

VALID_ROLES = {"citizen", "authority", "admin"}

# ── Guard ─────────────────────────────────────────────────────────────────────

def require_admin(current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required.")
    return current_user

# ── GET /admin/users ──────────────────────────────────────────────────────────

@router.get("/users")
def list_users(
    page:  int  = 1,
    limit: int  = 50,
    current_user: dict = Depends(require_admin),
):
    """Returns all registered users. Password hash is never returned."""
    skip  = (page - 1) * limit
    total = users_collection.count_documents({})
    docs  = users_collection.find(
        {},
        {"hashed_password": 0}   # exclude hash
    ).sort("created_at", -1).skip(skip).limit(limit)

    users = []
    for doc in docs:
        doc["id"]  = str(doc.pop("_id"))
        if isinstance(doc.get("created_at"), datetime):
            doc["created_at"] = doc["created_at"].isoformat()
        users.append(doc)

    return {"users": users, "total": total, "page": page}


# ── POST /admin/users ─────────────────────────────────────────────────────────

@router.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(
    body: dict,
    current_user: dict = Depends(require_admin),
):
    """
    Admin creates a new user with a specified role.
    Body: { username, email, password, role, dept? }
    dept is required when role = "authority".
    """
    username = (body.get("username") or "").strip()
    email    = (body.get("email")    or "").strip()
    password = (body.get("password") or "").strip()
    role     = (body.get("role")     or "citizen").strip()
    dept     = (body.get("dept")     or "").strip() or None

    # Validation
    if not username:
        raise HTTPException(status_code=400, detail="Username is required.")
    if not email:
        raise HTTPException(status_code=400, detail="Email is required.")
    if not password or len(password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters.")
    if role not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Role must be one of: {', '.join(VALID_ROLES)}.")
    if role == "authority" and not dept:
        raise HTTPException(status_code=400, detail="Department is required for authority users.")

    if users_collection.find_one({"username": username}):
        raise HTTPException(status_code=400, detail="Username already taken.")
    if users_collection.find_one({"email": email}):
        raise HTTPException(status_code=400, detail="Email already registered.")

    new_user = {
        "username":        username,
        "email":           email,
        "hashed_password": hash_password(password),
        "role":            role,
        "dept":            dept,
        "created_at":      datetime.now(timezone.utc),
    }
    result = users_collection.insert_one(new_user)
    return {"message": f"{role.capitalize()} user '{username}' created successfully.", "id": str(result.inserted_id)}