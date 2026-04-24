from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from src.retrieval.search_engine import SearchEngine

app = FastAPI(
    title="LegalMind API",
    description="REST API for the LegalMind semantic search engine.",
    version="1.0.0",
)

engine = SearchEngine()
# Note: we might need to lazily index, but we'll try indexing on startup
@app.on_event("startup")
def load_engine():
    try:
        engine.index()
    except Exception as e:
        print(f"Warning: Could not index on startup: {e}")


class SearchRequest(BaseModel):
    query: str
    top_k: int = 10
    year_filter: Optional[str] = "All"
    topic_filter: Optional[str] = "All"
    decision_filter: Optional[str] = "All"


class SearchResponse(BaseModel):
    results: List[Dict[str, Any]]
    count: int


@app.post("/search", response_model=SearchResponse)
def search(request: SearchRequest):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    
    try:
        results = engine.search(
            query=request.query,
            top_k=request.top_k,
            year_filter=request.year_filter,
            topic_filter=request.topic_filter,
            decision_filter=request.decision_filter
        )
        return SearchResponse(results=results, count=len(results))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health_check():
    return {"status": "ok", "indexed": engine._indexed}
