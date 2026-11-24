from pymongo import MongoClient

# Connect to MongoDB
MONGO_URI = "mongodb://localhost:27017/"

client = MongoClient(MONGO_URI)

# Select database
db = client["task_management"]

# Test connection
client.admin.command("ping")

print("MongoDB connected successfully!")