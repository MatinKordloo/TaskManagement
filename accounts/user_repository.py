from datetime import datetime, timezone

from bson import ObjectId

from config.mongo import db


# Connect to users collection in MongoDB
users_collection = db["users"]


def ensure_user_indexes():
    """
    Create unique indexes for username and email.
    This prevents duplicate accounts.
    """
    users_collection.create_index("username", unique=True)
    users_collection.create_index("email", unique=True)


def create_user(username, email, password_hash):
    """
    Save a new user in MongoDB.
    """

    now = datetime.now(timezone.utc)

    user_data = {
        "username": username,
        "email": email.lower().strip(),
        "password": password_hash,
        "created_at": now,
        "updated_at": now,
        "is_active": True,
    }

    result = users_collection.insert_one(user_data)

    user_data["_id"] = result.inserted_id

    return user_data


def get_user_by_email(email):
    """
    Find a user by email.
    """

    return users_collection.find_one({
        "email": email.lower().strip()
    })


def get_user_by_id(user_id):
    """
    Find a user by MongoDB ObjectId.
    """

    try:
        object_id = ObjectId(user_id)
    except Exception:
        return None

    return users_collection.find_one({
        "_id": object_id
    })