# Import datetime tools to store task timestamps
from datetime import datetime, timezone

# Import ObjectId to work with MongoDB document IDs
from bson import ObjectId

# Import the MongoDB database connection
from config.mongo import db


# Connect to the tasks collection in MongoDB
tasks_collection = db["tasks"]


def create_task(task_data):
    """
    Save a new task in MongoDB.
    """

    # Get the current date and time in UTC
    now = datetime.now(timezone.utc)

    # Set creation and update timestamps
    task_data["created_at"] = now
    task_data["updated_at"] = now

    # Insert the task document into MongoDB
    result = tasks_collection.insert_one(task_data)

    # Add the generated MongoDB ID to the task data
    task_data["_id"] = result.inserted_id

    # Return the saved task
    return task_data


def get_tasks_by_user(
    user_id,
    task_status=None,
    priority=None,
    sort_by="created_at",
    sort_order="newest_first"
):
    """
    Get tasks created by or assigned to a specific user.
    Filter tasks by status and priority.
    Sort tasks by creation date or priority.
    """

    # Find tasks created by the user or assigned to the user
    query = {
        "$or": [
            {"created_by": user_id},
            {"assigned_to": user_id}
        ]
    }

    # Add a status filter if a status was provided
    if task_status:
        query["status"] = task_status

    # Add a priority filter if a priority was provided
    if priority:
        query["priority"] = priority

    # Sort tasks by priority
    if sort_by == "priority":

        # Assign a numeric value to each priority level
        priority_order = {
            "high": 3,
            "medium": 2,
            "low": 1
        }

        # Retrieve tasks that match the query
        tasks = list(tasks_collection.find(query))

        # Sort tasks using their priority values
        tasks.sort(
            key=lambda task: priority_order.get(
                task.get("priority"),
                0
            ),
            reverse=(sort_order == "high_to_low")
        )

        # Return the sorted tasks
        return tasks

    # Choose ascending or descending order for creation date
    direction = 1 if sort_order == "oldest_first" else -1

    # Retrieve tasks and sort them by creation date
    return list(
        tasks_collection.find(query).sort("created_at", direction)
    )


def get_tasks_by_project(project_id, user_id):
    """
    Get all tasks belonging to a specific project.
    """

    # Find all tasks connected to the given project
    # Sort them from newest to oldest
    return list(
        tasks_collection.find({
            "project_id": project_id
        }).sort("created_at", -1)
    )


def get_task_by_id(task_id, user_id):
    """
    Find a task by ID and its creator.
    """

    # Convert the string ID into a MongoDB ObjectId
    try:
        object_id = ObjectId(task_id)
    except Exception:
        # Return None if the ID is not valid
        return None

    # Find a task with the given ID that was created by this user
    return tasks_collection.find_one({
        "_id": object_id,
        "created_by": user_id
    })


def get_accessible_task_by_id(task_id, user_id):
    """
    Find a task created by or assigned to a specific user.
    """

    # Convert the string ID into a MongoDB ObjectId
    try:
        object_id = ObjectId(task_id)
    except Exception:
        # Return None if the ID is not valid
        return None

    # Find a task created by the user or assigned to the user
    return tasks_collection.find_one({
        "_id": object_id,
        "$or": [
            {"created_by": user_id},
            {"assigned_to": user_id}
        ]
    })


def delete_task(task_id, user_id):
    """
    Delete a task owned by a specific user.
    """

    # First, check whether the task belongs to this user
    task = get_task_by_id(task_id, user_id)

    # Stop if the task does not exist or does not belong to the user
    if task is None:
        return False

    # Delete the task using its MongoDB ID
    tasks_collection.delete_one({
        "_id": task["_id"]
    })

    # Return True to indicate successful deletion
    return True


def update_task(task_id, user_id, task_data):
    """
    Update a task owned by a specific user.
    """

    # Check whether the task belongs to this user
    task = get_task_by_id(task_id, user_id)

    # Stop if the task does not exist or does not belong to the user
    if task is None:
        return None

    # Update the last modified timestamp
    task_data["updated_at"] = datetime.now(timezone.utc)

    # Update the task fields in MongoDB
    tasks_collection.update_one(
        {"_id": task["_id"]},
        {"$set": task_data}
    )

    # Retrieve and return the updated task
    return get_task_by_id(task_id, user_id)