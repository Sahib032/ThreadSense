import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv("MONGODB_URL")
DB_NAME = os.getenv("DB_NAME")

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
print("🔥 DB NAME:", DB_NAME)
print("🔥 Collections:", db.list_collection_names())
# Collections
users_collection = db["users"]
wardrobes_collection = db["wardrobes"]
suggestions_collection = db["suggestions"]