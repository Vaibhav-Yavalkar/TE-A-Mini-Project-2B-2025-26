from pymongo import MongoClient, GEOSPHERE
import os 
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv("MONGO_URL"))
db = client[os.getenv("DATABASE_NAME")]

users_collection = db["users"]
issues_collection = db["issues"]

# 2dsphere index on location.coordinates — required for heatmap queries.
# createIndex is idempotent: safe to call on every startup.
issues_collection.create_index([("location.coordinates", GEOSPHERE)])