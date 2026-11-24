import os

from pymongo import MongoClient
from dotenv import load_dotenv


# Load environment variables from .env
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))


# Get MongoDB connection URL
MONGO_URI = os.getenv("MONGO_URI")

# Connect to MongoDB
client = MongoClient(MONGO_URI)

# Select database
db = client["task_management"]

# Test connection
client.admin.command("ping")

print("MongoDB connected successfully!")