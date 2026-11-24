# Import datetime tools to store date and time information
from datetime import datetime, timezone

# Import ObjectId to work with MongoDB document IDs
from bson import ObjectId

# Import the MongoDB database connection
from config.mongo import db

# Import the function used to find users by email
from accounts.user_repository import get_user_by_email


# Select the projects collection from the MongoDB database
projects_collection = db["projects"]


# Create a new project and save it in MongoDB
def create_project(project_data):
    """
    Save a new project in MongoDB.
    """

    # Get the current date and time in UTC
    now = datetime.now(timezone.utc)

    # Start the project with an empty list of members
    project_data["members"] = []

    # Store the project creation time
    project_data["created_at"] = now

    # Store the last update time
    project_data["updated_at"] = now

    # Insert the new project document into MongoDB
    result = projects_collection.insert_one(project_data)

    # Add the MongoDB-generated ID to the project data
    project_data["_id"] = result.inserted_id

    # Return the created project
    return project_data


# Get all projects owned by or shared with a specific user
def get_projects_by_user(user_id):
    """
    Get all projects owned by or shared with a user.
    """

    # Find projects where the user is either the owner or a member
    # Convert the database cursor into a Python list
    # Sort projects by creation time, newest first
    return list(
        projects_collection.find({
            "$or": [
                {"owner_id": user_id},
                {"members": user_id}
            ]
        }).sort("created_at", -1)
    )


# Find a project owned by a specific user
def get_project_by_id(project_id, user_id):
    """
    Find a project owned by a specific user.
    """

    try:
        # Convert the project ID string into a MongoDB ObjectId
        object_id = ObjectId(project_id)

    except Exception:
        # Return None if the project ID is invalid
        return None

    # Find a project with the given ID and owner
    return projects_collection.find_one({
        "_id": object_id,
        "owner_id": user_id
    })


# Find a project if the user is its owner or a member
def get_accessible_project_by_id(project_id, user_id):
    """
    Find a project if the user is its owner or a member.
    """

    try:
        # Convert the project ID string into a MongoDB ObjectId
        object_id = ObjectId(project_id)

    except Exception:
        # Return None if the project ID is invalid
        return None

    # Find a project where the user is either the owner or a member
    return projects_collection.find_one({
        "_id": object_id,
        "$or": [
            {"owner_id": user_id},
            {"members": user_id}
        ]
    })


# Add a user to a project's members list
def add_project_member(project_id, owner_id, member_id):
    """
    Add a user to a project's members.
    Only the project owner can add members.
    """

    # Check that the project exists and belongs to the owner
    project = get_project_by_id(project_id, owner_id)

    # Stop if the project was not found
    if project is None:
        return False

    # Update the project document in MongoDB
    projects_collection.update_one(
        {"_id": project["_id"]},
        {
            # Add the member only if they are not already in the list
            "$addToSet": {
                "members": member_id
            },

            # Update the last modification time
            "$set": {
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    # Return True after the update operation
    return True


# Update an existing project owned by a specific user
def update_project(project_id, user_id, project_data):
    """
    Update a project owned by a specific user.
    """

    # Find the project and check that it belongs to the user
    project = get_project_by_id(project_id, user_id)

    # Stop if the project does not exist or does not belong to the user
    if project is None:
        return None

    # Update the project's last modification time
    project_data["updated_at"] = datetime.now(timezone.utc)

    # Update the project fields in MongoDB
    projects_collection.update_one(
        {"_id": project["_id"]},
        {"$set": project_data}
    )

    # Return the updated project from MongoDB
    return get_project_by_id(project_id, user_id)


# Delete a project owned by a specific user
def delete_project(project_id, user_id):
    """
    Delete a project owned by a specific user.
    """

    # Find the project and check that it belongs to the user
    project = get_project_by_id(project_id, user_id)

    # Stop if the project does not exist or does not belong to the user
    if project is None:
        return False

    # Delete the project document from MongoDB
    projects_collection.delete_one({
        "_id": project["_id"]
    })

    # Return True after successful deletion
    return True