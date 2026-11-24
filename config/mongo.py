import os

from pymongo import MongoClient
from dotenv import load_dotenv


# Get the main project directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Load environment variables from the .env file
load_dotenv(os.path.join(BASE_DIR, ".env"))


# Get the MongoDB connection URL from environment variables
MONGO_URI = os.getenv("MONGO_URI")


# Create a MongoDB client using the connection URL
client = MongoClient(MONGO_URI)


# Select the project database
db = client["task_management"]


# Check if the MongoDB connection is working
client.admin.command("ping")


# Print a success message after connecting to MongoDB
print("MongoDB connected successfully!")