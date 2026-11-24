from datetime import datetime, timezone

from bson import ObjectId

from config.mongo import db


# Select the users collection from the MongoDB database
users_collection = db["users"]


# Create unique indexes for username and email
def ensure_user_indexes():
    """
    Create unique indexes for username and email.
    This prevents duplicate accounts.
    """

    # Make sure each username belongs to only one user
    users_collection.create_index("username", unique=True)

    # Make sure each email belongs to only one user
    users_collection.create_index("email", unique=True)


# Create a new user and save it in MongoDB
def create_user(username, email, password_hash):
    """
    Save a new user in MongoDB.
    """

    # Get the current date and time in UTC
    now = datetime.now(timezone.utc)

    # Prepare the user information before saving it
    user_data = {
        "username": username,

        # Remove extra spaces and convert the email to lowercase
        "email": email.lower().strip(),

        # Store the hashed password instead of the original password
        "password": password_hash,

        # Save the account creation time
        "created_at": now,

        # Save the last update time
        "updated_at": now,

        # New user accounts are active by default
        "is_active": True,
    }

    # Insert the new user document into MongoDB
    result = users_collection.insert_one(user_data)

    # Add the MongoDB-generated ID to the user information
    user_data["_id"] = result.inserted_id

    # Return the saved user information
    return user_data


# Find a user in MongoDB using their email address
def get_user_by_email(email):
    """
    Find a user by email.
    """

    # Search for a user with the given email
    # Convert the email to lowercase and remove extra spaces
    return users_collection.find_one({
        "email": email.lower().strip()
    })


# Find a user in MongoDB using their ID
def get_user_by_id(user_id):
    """
    Find a user by MongoDB ObjectId.
    """

    try:
        # Convert the user ID string into a MongoDB ObjectId
        object_id = ObjectId(user_id)

    except Exception:
        # Return None if the provided ID is not valid
        return None

    # Search for a user with the matching MongoDB ID
    return users_collection.find_one({
        "_id": object_id
    })