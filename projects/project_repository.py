from datetime import datetime, timezone

from bson import ObjectId

from config.mongo import db

from accounts.user_repository import get_user_by_email


# Connect to projects collection in MongoDB
projects_collection = db["projects"]


def create_project(project_data):
    """
    Save a new project in MongoDB.
    """

    now = datetime.now(timezone.utc)

    project_data["members"] = []
    project_data["created_at"] = now
    project_data["updated_at"] = now

    result = projects_collection.insert_one(project_data)

    project_data["_id"] = result.inserted_id

    return project_data


def get_projects_by_user(user_id):
    """
    Get all projects owned by or shared with a user.
    """

    return list(
        projects_collection.find({
            "$or": [
                {"owner_id": user_id},
                {"members": user_id}
            ]
        }).sort("created_at", -1)
    )


def get_project_by_id(project_id, user_id):
    """
    Find a project owned by a specific user.
    """

    try:
        object_id = ObjectId(project_id)
    except Exception:
        return None

    return projects_collection.find_one({
        "_id": object_id,
        "owner_id": user_id
    })


def get_accessible_project_by_id(project_id, user_id):
    """
    Find a project if the user is its owner or a member.
    """

    try:
        object_id = ObjectId(project_id)
    except Exception:
        return None

    return projects_collection.find_one({
        "_id": object_id,
        "$or": [
            {"owner_id": user_id},
            {"members": user_id}
        ]
    })


def add_project_member(project_id, owner_id, member_id):
    """
    Add a user to a project's members.
    Only the project owner can add members.
    """

    project = get_project_by_id(project_id, owner_id)

    if project is None:
        return False

    projects_collection.update_one(
        {"_id": project["_id"]},
        {
            "$addToSet": {
                "members": member_id
            },
            "$set": {
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return True


def update_project(project_id, user_id, project_data):
    """
    Update a project owned by a specific user.
    """

    project = get_project_by_id(project_id, user_id)

    if project is None:
        return None

    project_data["updated_at"] = datetime.now(timezone.utc)

    projects_collection.update_one(
        {"_id": project["_id"]},
        {"$set": project_data}
    )

    return get_project_by_id(project_id, user_id)


def delete_project(project_id, user_id):
    """
    Delete a project owned by a specific user.
    """

    project = get_project_by_id(project_id, user_id)

    if project is None:
        return False

    projects_collection.delete_one({
        "_id": project["_id"]
    })

    return True