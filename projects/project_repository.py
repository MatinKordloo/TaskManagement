from datetime import datetime, timezone

from bson import ObjectId

from config.mongo import db


projects_collection = db["projects"]


def create_project(project_data):
    now = datetime.now(timezone.utc)

    project_data["created_at"] = now
    project_data["updated_at"] = now

    result = projects_collection.insert_one(project_data)
    project_data["_id"] = result.inserted_id

    return project_data


def get_projects_by_workspace(workspace_id):
    return list(
        projects_collection.find({
            "workspace_id": workspace_id
        }).sort("created_at", -1)
    )


def get_project_by_id(project_id):
    try:
        object_id = ObjectId(project_id)
    except Exception:
        return None

    return projects_collection.find_one({
        "_id": object_id
    })


def update_project(project_id, project_data):
    project = get_project_by_id(project_id)

    if project is None:
        return None

    project_data["updated_at"] = datetime.now(timezone.utc)

    projects_collection.update_one(
        {"_id": project["_id"]},
        {"$set": project_data}
    )

    return get_project_by_id(project_id)


def delete_project(project_id):
    project = get_project_by_id(project_id)

    if project is None:
        return False

    result = projects_collection.delete_one({
        "_id": project["_id"]
    })

    return result.deleted_count == 1
