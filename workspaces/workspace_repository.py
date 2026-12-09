from datetime import datetime, timezone

from bson import ObjectId

from config.mongo import db


workspaces_collection = db["workspaces"]


def create_workspace(workspace_data):
    now = datetime.now(timezone.utc)

    workspace_data["created_at"] = now
    workspace_data["updated_at"] = now

    result = workspaces_collection.insert_one(workspace_data)
    workspace_data["_id"] = result.inserted_id

    return workspace_data


def get_workspace_by_id(workspace_id):
    try:
        object_id = ObjectId(workspace_id)
    except Exception:
        return None

    return workspaces_collection.find_one({
        "_id": object_id
    })


def get_user_workspaces(user_id):
    from workspaces.member_repository import get_user_workspace_memberships

    memberships = get_user_workspace_memberships(user_id)

    workspace_ids = []

    for item in memberships:
        try:
            workspace_ids.append(ObjectId(item["workspace_id"]))
        except Exception:
            continue

    return list(workspaces_collection.find({
        "_id": {"$in": workspace_ids}
    }))


def update_workspace(workspace_id, workspace_data):
    workspace = get_workspace_by_id(workspace_id)

    if workspace is None:
        return None

    workspace_data["updated_at"] = datetime.now(timezone.utc)

    workspaces_collection.update_one(
        {"_id": workspace["_id"]},
        {"$set": workspace_data}
    )

    return get_workspace_by_id(workspace_id)


def transfer_workspace_ownership(workspace_id, new_owner_id):
    workspace = get_workspace_by_id(workspace_id)

    if workspace is None:
        return False

    result = workspaces_collection.update_one(
        {
            "_id": workspace["_id"]
        },
        {
            "$set": {
                "owner_id": new_owner_id,
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return result.modified_count == 1


def delete_workspace(workspace_id):
    workspace = get_workspace_by_id(workspace_id)

    if workspace is None:
        return False

    result = workspaces_collection.delete_one({
        "_id": workspace["_id"]
    })

    return result.deleted_count == 1