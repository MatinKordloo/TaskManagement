from datetime import datetime, timezone

from bson import ObjectId

from config.mongo import db


subtasks_collection = db["subtasks"]


def create_subtask(subtask_data):
    """Save a new subtask in MongoDB."""

    now = datetime.now(timezone.utc)

    subtask_data["created_at"] = now
    subtask_data["updated_at"] = now

    result = subtasks_collection.insert_one(subtask_data)

    subtask_data["_id"] = result.inserted_id

    return subtask_data


def get_subtasks_by_task(task_id):
    """Get all subtasks belonging to a task."""

    return list(
        subtasks_collection.find({
            "task_id": task_id
        }).sort("created_at", 1)
    )


def get_subtask_by_id(subtask_id):
    """Find a subtask by its MongoDB ID."""

    try:
        object_id = ObjectId(subtask_id)
    except Exception:
        return None

    return subtasks_collection.find_one({
        "_id": object_id
    })


def update_subtask(subtask_id, subtask_data):
    """Update a subtask in MongoDB."""

    subtask = get_subtask_by_id(subtask_id)

    if subtask is None:
        return None

    subtask_data["updated_at"] = datetime.now(timezone.utc)

    subtasks_collection.update_one(
        {"_id": subtask["_id"]},
        {"$set": subtask_data}
    )

    return get_subtask_by_id(subtask_id)


def delete_subtask(subtask_id):
    """Delete a subtask from MongoDB."""

    subtask = get_subtask_by_id(subtask_id)

    if subtask is None:
        return False

    result = subtasks_collection.delete_one({
        "_id": subtask["_id"]
    })

    return result.deleted_count == 1


def delete_subtasks_by_task(task_id):
    """Delete all subtasks belonging to a task."""

    result = subtasks_collection.delete_many({
        "task_id": task_id
    })

    return result.deleted_count
