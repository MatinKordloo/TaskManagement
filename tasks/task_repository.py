from datetime import datetime, timezone

from bson import ObjectId

from config.mongo import db


tasks_collection = db["tasks"]


def create_task(task_data):
    """
    Save a new task in MongoDB.
    """

    now = datetime.now(timezone.utc)

    task_data["created_at"] = now
    task_data["updated_at"] = now

    result = tasks_collection.insert_one(task_data)

    task_data["_id"] = result.inserted_id

    return task_data


def get_tasks_by_project(
    project_id,
    task_status=None,
    priority=None,
    sort_by="created_at",
    sort_order="newest_first"
):
    """
    Get tasks belonging to a project with optional filters and sorting.
    """

    query = {
        "project_id": project_id
    }

    if task_status:
        query["status"] = task_status

    if priority:
        query["priority"] = priority

    if sort_by == "priority":
        priority_order = {
            "critical": 4,
            "high": 3,
            "medium": 2,
            "low": 1
        }

        tasks = list(tasks_collection.find(query))

        tasks.sort(
            key=lambda task: priority_order.get(
                task.get("priority"),
                0
            ),
            reverse=(sort_order == "high_to_low")
        )

        return tasks

    direction = 1 if sort_order == "oldest_first" else -1

    return list(
        tasks_collection.find(query).sort("created_at", direction)
    )


def get_task_by_id(task_id):
    """
    Find a task by its MongoDB ID.
    """

    try:
        object_id = ObjectId(task_id)
    except Exception:
        return None

    return tasks_collection.find_one({
        "_id": object_id
    })


def update_task(task_id, task_data):
    """
    Update a task in MongoDB.
    """

    task = get_task_by_id(task_id)

    if task is None:
        return None

    task_data["updated_at"] = datetime.now(timezone.utc)

    tasks_collection.update_one(
        {"_id": task["_id"]},
        {"$set": task_data}
    )

    return get_task_by_id(task_id)


def delete_task(task_id):
    """
    Delete a task from MongoDB.
    """

    task = get_task_by_id(task_id)

    if task is None:
        return False

    result = tasks_collection.delete_one({
        "_id": task["_id"]
    })

    return result.deleted_count == 1
