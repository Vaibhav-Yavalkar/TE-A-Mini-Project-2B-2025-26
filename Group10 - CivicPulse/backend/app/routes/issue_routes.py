from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File, Form, BackgroundTasks
from datetime import datetime, timezone
from bson import ObjectId
from typing import Optional
import shutil, os, uuid, threading

from app.database import issues_collection, users_collection
from app.auth.jwt_handler import get_current_user
from app.services.email_service import send_resolution_email
from app.services.ml_service import predict_issue

router = APIRouter(prefix="/issues", tags=["Issues"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

VALID_STATUSES  = {"Pending", "In Progress", "Resolved"}
VALID_URGENCIES = {"Low", "Medium", "High", "Critical"}
VALID_SOURCES   = {"user_reported", "twitter", "facebook", "reddit"}

# ── Helpers ───────────────────────────────────────────────────────────────────

def serialize(issue: dict) -> dict:
    issue["id"] = str(issue.pop("_id"))
    if isinstance(issue.get("created_at"), datetime):
        issue["created_at"] = issue["created_at"].isoformat()
    if isinstance(issue.get("updated_at"), datetime):
        issue["updated_at"] = issue["updated_at"].isoformat()
    return issue

def fallback_department(description: str) -> str:
    text = description.lower()
    if any(k in text for k in ["road", "pothole", "bridge", "footpath", "pavement"]):
        return "Road & Infrastructure"
    if any(k in text for k in ["light", "electricity", "power", "electric", "streetlight"]):
        return "Electricity"
    if any(k in text for k in ["water", "pipe", "leak", "supply", "sewage", "drain"]):
        return "Water Supply"
    if any(k in text for k in ["garbage", "waste", "trash", "sanitation", "dump", "litter"]):
        return "Sanitation"
    if any(k in text for k in ["crime", "safety", "police", "theft", "accident", "fire"]):
        return "Public Safety"
    return "General"

def resolve_user_id(username: str) -> str:
    db_user = users_collection.find_one({"username": username}, {"_id": 1})
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found.")
    return str(db_user["_id"])


# ── POST /issues ──────────────────────────────────────────────────────────────

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_issue(
    description:    str                  = Form(...),
    urgency:        str                  = Form("Medium"),
    location_label: str                  = Form(...),
    source:         str                  = Form("user_reported"),
    lat:            Optional[float]      = Form(None),
    lng:            Optional[float]      = Form(None),
    image:          Optional[UploadFile] = File(None),
    current_user:   dict                 = Depends(get_current_user),
):
    if urgency not in VALID_URGENCIES:
        raise HTTPException(status_code=400, detail="Invalid urgency.")
    if source not in VALID_SOURCES:
        raise HTTPException(status_code=400, detail="Invalid source.")

    user_doc = users_collection.find_one(
        {"username": current_user["sub"]},
        {"_id": 1, "email": 1}
    )
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")

    user_id = str(user_doc["_id"])

    # ── Image Upload ──────────────────────────────────────────────────────────
    image_url = None
    if image and image.filename:
        ext      = os.path.splitext(image.filename)[-1].lower()
        filename = f"{uuid.uuid4().hex}{ext}"
        filepath = os.path.join(UPLOAD_DIR, filename)
        with open(filepath, "wb") as f:
            shutil.copyfileobj(image.file, f)
        image_url = f"/uploads/{filename}"

    # ── ML Prediction ─────────────────────────────────────────────────────────
    ml_source = "nlp"
    try:
        ai_result        = predict_issue(description)
        final_department = ai_result["department"]
        final_urgency    = ai_result["urgency"]
        ml_source        = ai_result.get("source", "nlp")  # "nlp" | "cnn+nlp" etc.
    except Exception as e:
        print("ML Error:", e)
        final_department = fallback_department(description)
        final_urgency    = urgency if urgency in VALID_URGENCIES else "Medium"

    # ── Location ──────────────────────────────────────────────────────────────
    location = {"label": location_label}
    if lat is not None and lng is not None:
        location = {
            "type":        "Point",
            "coordinates": [lng, lat],
            "label":       location_label,
        }

    # ── ml_predictions sub-document ───────────────────────────────────────────
    # Stored nested so IssueCard can read issue.ml_predictions.department etc.
    ml_predictions = {
        "department": final_department,
        "urgency":    final_urgency,
        "source":     ml_source,        # which model produced this
        "used_image": image_url is not None,
    }

    # ── Mongo Document ────────────────────────────────────────────────────────
    issue = {
        "description":    description,
        "urgency":        final_urgency,        # top-level for filtering/sorting
        "status":         "Pending",
        "department":     final_department,     # top-level for routing/filtering
        "ml_predictions": ml_predictions,       # nested for display in IssueCard
        "location":       location,
        "image_url":      image_url,
        "upvotes":        0,
        "upvoted_by":     [],
        "source":         source,
        "source_metadata": None,
        "user_id":        user_id,
        "username":       current_user["sub"],
        "user_email":     user_doc.get("email"),
        "created_at":     datetime.now(timezone.utc),
        "updated_at":     datetime.now(timezone.utc),
    }

    result = issues_collection.insert_one(issue)

    # ── Return ML result to frontend so ReportIssuePage can display it ────────
    return {
        "message":        "Issue reported successfully.",
        "id":             str(result.inserted_id),
        "ml_predictions": ml_predictions,   # ← this is what ReportIssuePage reads
    }


# ── GET /issues ───────────────────────────────────────────────────────────────

@router.get("/")
def get_issues(
    page:          int           = 1,
    limit:         int           = 20,
    status_filter: Optional[str] = None,
    urgency:       Optional[str] = None,
    department:    Optional[str] = None,
    source:        Optional[str] = None,
    sort_by:       str           = "newest",
    current_user:  dict          = Depends(get_current_user),
):
    query = {}
    if current_user.get("role") == "authority":
        query["department"] = current_user.get("dept")
    elif department:
        query["department"] = department

    if status_filter: query["status"]  = status_filter
    if urgency:       query["urgency"] = urgency
    if source:        query["source"]  = source

    sort_map = {
        "newest":       [("created_at", -1)],
        "oldest":       [("created_at",  1)],
        "most_upvoted": [("upvotes",    -1)],
    }
    sort  = sort_map.get(sort_by, sort_map["newest"])
    skip  = (page - 1) * limit
    total = issues_collection.count_documents(query)
    docs  = issues_collection.find(query).sort(sort).skip(skip).limit(limit)

    return {
        "issues": [serialize(doc) for doc in docs],
        "total":  total,
        "page":   page,
        "pages":  (total + limit - 1) // limit,
    }


# ── GET /issues/mine ──────────────────────────────────────────────────────────

@router.get("/mine")
def get_my_issues(
    page:         int  = 1,
    limit:        int  = 20,
    sort_by:      str  = "newest",
    current_user: dict = Depends(get_current_user),
):
    user_id = resolve_user_id(current_user["sub"])
    query   = {"user_id": user_id}

    sort_map = {
        "newest":       [("created_at", -1)],
        "oldest":       [("created_at",  1)],
        "most_upvoted": [("upvotes",    -1)],
    }
    sort  = sort_map.get(sort_by, sort_map["newest"])
    skip  = (page - 1) * limit
    total = issues_collection.count_documents(query)
    docs  = issues_collection.find(query).sort(sort).skip(skip).limit(limit)

    return {
        "issues": [serialize(doc) for doc in docs],
        "total":  total,
        "page":   page,
        "pages":  (total + limit - 1) // limit,
    }


# ── GET /issues/heatmap ───────────────────────────────────────────────────────

@router.get("/heatmap")
def get_heatmap(current_user: dict = Depends(get_current_user)):
    query = {"location.coordinates": {"$exists": True}}
    if current_user.get("role") == "authority":
        query["department"] = current_user.get("dept")

    docs   = issues_collection.find(query, {"location": 1, "upvotes": 1})
    points = []
    for doc in docs:
        coords = doc.get("location", {}).get("coordinates")
        if coords and len(coords) == 2:
            lng, lat = coords
            points.append({"lat": lat, "lng": lng, "weight": max(1, doc.get("upvotes", 0))})

    return {"points": points}


# ── PATCH /issues/{id}/status ─────────────────────────────────────────────────

@router.patch("/{issue_id}/status")
async def update_status(
    issue_id:         str,
    body:             dict,
    background_tasks: BackgroundTasks,
    current_user:     dict = Depends(get_current_user),
):
    if current_user.get("role") not in {"authority", "admin"}:
        raise HTTPException(status_code=403, detail="Not authorized to update issue status.")

    new_status = body.get("status")
    if new_status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status.")

    issue = issues_collection.find_one({"_id": ObjectId(issue_id)})
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found.")

    updated_at = datetime.now(timezone.utc)
    issues_collection.update_one(
        {"_id": ObjectId(issue_id)},
        {"$set": {"status": new_status, "updated_at": updated_at}},
    )

    if new_status == "Resolved" and issue.get("source") == "user_reported" and issue.get("user_id"):
    # 1. Add 'async' right here before 'def'
        async def _send():
            try:
                reporter = users_collection.find_one(
                    {"_id": ObjectId(issue["user_id"])},
                    {"email": 1, "username": 1}
                )
                if reporter and reporter.get("email"):
                    issue["updated_at"] = updated_at
                    issue["username"] = reporter.get("username", issue.get("username", "Citizen"))
                    
                    # 2. Add 'await' right here before calling the email function
                    await send_resolution_email(
                        user_email=reporter["email"],
                        issue=issue,
                    )
            except Exception as e:
                import logging
                logging.getLogger(__name__).error(f"Resolution email error: {e}")
        await _send()

    return {"message": "Status updated.", "status": new_status}


# ── DELETE /issues/{id} ───────────────────────────────────────────────────────

@router.delete("/{issue_id}", status_code=status.HTTP_200_OK)
def delete_issue(
    issue_id:     str,
    current_user: dict = Depends(get_current_user),
):
    issue = issues_collection.find_one({"_id": ObjectId(issue_id)})
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found.")

    user_id  = resolve_user_id(current_user["sub"])
    is_admin = current_user.get("role") == "admin"
    is_owner = issue.get("user_id") == user_id

    if not is_owner and not is_admin:
        raise HTTPException(status_code=403, detail="You can only delete your own issues.")

    if issue.get("image_url"):
        filepath = issue["image_url"].lstrip("/")
        if os.path.exists(filepath):
            os.remove(filepath)

    issues_collection.delete_one({"_id": ObjectId(issue_id)})
    return {"message": "Issue deleted successfully."}


# ── POST /issues/{id}/upvote ──────────────────────────────────────────────────

@router.post("/{issue_id}/upvote")
def upvote_issue(
    issue_id:     str,
    current_user: dict = Depends(get_current_user),
):
    user_id = resolve_user_id(current_user["sub"])
    issue   = issues_collection.find_one({"_id": ObjectId(issue_id)})
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found.")

    already_upvoted = user_id in issue.get("upvoted_by", [])

    if already_upvoted:
        issues_collection.update_one(
            {"_id": ObjectId(issue_id)},
            {"$inc": {"upvotes": -1}, "$pull": {"upvoted_by": user_id}},
        )
        return {"message": "Upvote removed.", "upvoted": False}
    else:
        issues_collection.update_one(
            {"_id": ObjectId(issue_id)},
            {"$inc": {"upvotes": 1}, "$addToSet": {"upvoted_by": user_id}},
        )
        return {"message": "Upvoted.", "upvoted": True}