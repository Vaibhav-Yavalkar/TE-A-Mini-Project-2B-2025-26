# Pulls civic issue posts from configured subreddits using Reddit's
# public JSON API (no OAuth, no API key required for read-only access).
#
# Pipeline per post:
#   1. Fetch subreddit /new.json
#   2. Keyword pre-filter  — discard clearly non-civic posts cheaply
#   3. Deduplication       — skip if reddit_id already in DB
#   4. AI classification   — map to a department (reuses classify_department)
#   5. Insert into MongoDB with source="reddit" and full source_metadata

import os
import logging
import httpx
from datetime import datetime, timezone
from app.database import issues_collection
from app.services.ml_service import predict_issue
from app.routes.issue_routes import fallback_department

logger = logging.getLogger(__name__)

# ── Config (set these in your .env) ──────────────────────────────────────────
#
# REDDIT_SUBREDDITS=pune,mumbai,bangalore,delhi
# REDDIT_POST_LIMIT=25          # posts fetched per subreddit per run
# REDDIT_USER_AGENT=civicpulse-ingestion/1.0

SUBREDDITS  = [s.strip() for s in os.getenv("REDDIT_SUBREDDITS", "pune,mumbai").split(",")]
POST_LIMIT  = int(os.getenv("REDDIT_POST_LIMIT", "25"))
USER_AGENT  = os.getenv("REDDIT_USER_AGENT", "civicpulse-ingestion/1.0")

# ── Civic keyword pre-filter ──────────────────────────────────────────────────
# Post must contain at least one of these in its title or body.
# Add more as needed — cheap string match before any heavy processing.
CIVIC_KEYWORDS = [
    "pothole", "road", "footpath", "pavement", "bridge", "traffic",
    "streetlight", "electricity", "power cut", "blackout", "electric",
    "water", "pipeline", "sewage", "drain", "flood", "leak",
    "garbage", "waste", "trash", "litter", "sanitation", "dump",
    "police", "crime", "safety", "theft", "accident",
    "civic", "municipal", "bmc", "pmc", "nmc", "complaint", "issue",
    "fix", "repair", "broken", "damaged", "infrastructure",
    "footpath", "dirty water", "contaminated water", "drainage",
]

NON_CIVIC_WORDS = [
    "movie","job","hiring","dating","relationship",
    "buy","sell","restaurant","netflix","travel","exam"
]

def is_civic_post(title: str, body: str) -> bool:
    """Returns True if the post contains at least one civic keyword."""
    text = (title + " " + body).lower()
    return (
        any(kw in text for kw in CIVIC_KEYWORDS)
        and not any(kw in text for kw in NON_CIVIC_WORDS)
    )

# ── Deduplication ─────────────────────────────────────────────────────────────
def already_ingested(reddit_id: str) -> bool:
    """Check if this reddit post ID is already in the DB."""
    return issues_collection.find_one(
        {"source_metadata.reddit_id": reddit_id},
        {"_id": 1}
    ) is not None

# ── Fetch one subreddit ───────────────────────────────────────────────────────
async def fetch_subreddit(client: httpx.AsyncClient, subreddit: str) -> list[dict]:
    """
    Fetches /new posts from a subreddit using Reddit's public JSON API.
    Returns a list of raw post dicts.
    """
    url    = f"https://www.reddit.com/r/{subreddit}/new.json"
    params = {"limit": POST_LIMIT}
    headers = {"User-Agent": USER_AGENT}

    try:
        resp = await client.get(url, params=params, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        return data.get("data", {}).get("children", [])
    except Exception as e:
        logger.warning(f"Failed to fetch r/{subreddit}: {e}")
        return []

# ── Map one Reddit post → MongoDB issue document ──────────────────────────────
def build_issue_document(post: dict, subreddit: str) -> dict | None:
    """
    Maps a raw Reddit post to our issue document shape.
    Returns None if the post should be skipped.
    """
    p = post.get("data", {})

    reddit_id   = p.get("id", "")
    title       = p.get("title", "").strip()
    body        = p.get("selftext", "").strip()
    author      = p.get("author", "[deleted]")
    score       = p.get("score", 0)           # Reddit upvotes (net)
    created_utc = p.get("created_utc")        # Unix timestamp (UTC)
    permalink   = p.get("permalink", "")
    url         = p.get("url", "")
    is_image    = url.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".webp"))

    # Skip deleted / removed posts
    if not title or body in ("[removed]", "[deleted]"):
        body = ""

    # Combine title + body as the description — title alone is often enough
    description = f"{title}\n\n{body}".strip() if body else title
    if not description:
        return None

    # ── Keyword pre-filter ────────────────────────────────────────────────
    if not is_civic_post(title, body):
        return None

    # ── Deduplication ─────────────────────────────────────────────────────
    if already_ingested(reddit_id):
        return None

    # ── AI department classification ──────────────────────────────────────
    try:
        ai_result = predict_issue(description)
        final_department = ai_result["department"]
        final_urgency    = ai_result["urgency"]
    except Exception as e:
        print("ML Error:", e)
        final_department = fallback_department(description)
        final_urgency    = "Medium"

    # ── Timestamp ─────────────────────────────────────────────────────────
    if created_utc:
        created_at = datetime.fromtimestamp(created_utc, tz=timezone.utc)
    else:
        created_at = datetime.now(timezone.utc)

    # ── Build document ────────────────────────────────────────────────────
    return {
        "description": description,
        "urgency":     final_urgency,
        "status":      "Pending",
        "department":  final_department,
        "location": {
            "label":       f"r/{subreddit}",   # Subreddit as location proxy
            "coordinates": None,               # Reddit posts have no geo data
        },
        "image_url":   url if is_image else None,
        "upvotes":     max(0, score),          # Reddit net score as upvote seed
        "upvoted_by":  [],
        "source":      "reddit",
        "source_metadata": {
            "reddit_id":    reddit_id,
            "author":       author,
            "subreddit":    subreddit,
            "original_url": f"https://www.reddit.com{permalink}",
            "score":        score,
            "scraped_at":   datetime.now(timezone.utc).isoformat(),
        },
        "user_id":  None,              # No CivicPulse user — scraped content
        "username": f"u/{author}",     # Reddit username as display name
        "created_at": created_at,
        "updated_at": datetime.now(timezone.utc),
    }

# ── Main ingestion entry point ────────────────────────────────────────────────
async def run_reddit_ingestion() -> dict:
    """
    Runs the full ingestion pipeline across all configured subreddits.
    Returns a summary dict: { fetched, inserted, skipped }.
    """
    summary = {"fetched": 0, "inserted": 0, "skipped": 0}

    async with httpx.AsyncClient() as client:
        for subreddit in SUBREDDITS:
            posts = await fetch_subreddit(client, subreddit)
            summary["fetched"] += len(posts)

            for post in posts:
                doc = build_issue_document(post, subreddit)
                if doc is None:
                    summary["skipped"] += 1
                    continue
                try:
                    issues_collection.insert_one(doc)
                    summary["inserted"] += 1
                    logger.info(f"Inserted: r/{subreddit} — {post.get('data',{}).get('title','')[:60]}")
                except Exception as e:
                    logger.error(f"Insert failed: {e}")
                    summary["skipped"] += 1

    logger.info(f"Reddit ingestion complete: {summary}")
    return summary