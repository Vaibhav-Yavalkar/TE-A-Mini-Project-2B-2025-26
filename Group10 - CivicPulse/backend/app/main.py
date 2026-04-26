from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.routes.auth_routes import router as auth_router
from app.routes.geocode_routes import router as geocode_router
from app.routes.issue_routes import router as issue_router
from app.routes.ingestion_routes import router as ingestion_router
from app.routes.admin_routes import router as admin_router
from app.services.ml_service import load_models

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Loading ML model...")
    load_models()
    print("ML model loaded successfully!")
    yield
    print("Shutting down...")

# Lifespan manages the Reddit scheduler — starts on boot, stops on shutdown
app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded images as static files at /uploads/<filename>
# This is a local dev setup — swap for S3/CDN in production.
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(auth_router)
app.include_router(geocode_router)
app.include_router(issue_router)
app.include_router(ingestion_router)
app.include_router(admin_router)