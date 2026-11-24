# Import APIView to create class-based API views
from rest_framework.views import APIView

# Import Response to send API responses
from rest_framework.response import Response

# Import HTTP status codes
from rest_framework import status

# Import permission to allow only authenticated users
from rest_framework.permissions import IsAuthenticated

# Import tools for documenting API endpoints in Swagger
from drf_spectacular.utils import extend_schema, OpenApiParameter

# Import functions used to find projects in MongoDB
from projects.project_repository import (
    get_project_by_id,
    get_accessible_project_by_id,
)

# Import the function used to find users by their ID
from accounts.user_repository import get_user_by_id

# Import the serializer used to validate task data
from .serializers import TaskSerializer

# Import functions used to manage tasks in MongoDB
from .task_repository import (
    create_task,
    get_tasks_by_user,
    get_tasks_by_project,
    get_task_by_id,
    get_accessible_task_by_id,
    update_task,
    delete_task,
)


# Handle task creation and task listing
class TaskListCreateView(APIView):

    # Allow access only to authenticated users
    permission_classes = [IsAuthenticated]

    # Document the task creation endpoint in Swagger
    @extend_schema(
        auth=[{"BearerAuth": []}],
        request=TaskSerializer,
        responses={201: dict, 400: dict, 404: dict},
    )

    # Handle POST requests to create a new task
    def post(self, request):

        # Create a serializer to validate the submitted task data
        serializer = TaskSerializer(data=request.data)

        # Check whether the submitted data is valid
        if serializer.is_valid():

            # Get the validated task data
            task_data = serializer.validated_data

            # Find the project owned by the authenticated user
            project = get_project_by_id(
                task_data["project_id"],
                request.user.id
            )

            # Check whether the project exists and belongs to the user
            if project is None:
                return Response(
                    {"error": "Project not found."},
                    status=status.HTTP_404_NOT_FOUND
                )

            # Get the ID of the user assigned to the task, if provided
            assigned_to = task_data.get("assigned_to")

            # Check whether a user has been assigned to the task
            if assigned_to is not None:

                # Find the assigned user in MongoDB
                assigned_user = get_user_by_id(assigned_to)

                # Check whether the assigned user exists
                if assigned_user is None:
                    return Response(
                        {"error": "Assigned user not found."},
                        status=status.HTTP_404_NOT_FOUND
                    )

                # Create a list of users allowed to receive this task
                # The project owner and its members are included
                allowed_users = [
                    project["owner_id"]
                ] + project.get("members", [])

                # Check whether the assigned user belongs to the project
                if assigned_to not in allowed_users:
                    return Response(
                        {
                            "error": "Assigned user is not a member of this project."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

            # Store the ID of the user who created the task
            task_data["created_by"] = request.user.id

            # Save the new task in MongoDB
            task = create_task(task_data)

            # Return a success response with the created task information
            return Response(
                {
                    "message": "Task created successfully.",
                    "task": {
                        "id": str(task["_id"]),
                        "title": task["title"],
                        "description": task["description"],
                        "status": task["status"],
                        "priority": task["priority"],
                        "project_id": task["project_id"],
                        "assigned_to": task.get("assigned_to"),
                    }
                },
                status=status.HTTP_201_CREATED
            )

        # Return validation errors if the submitted data is invalid
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # Document the task listing endpoint and its query parameters in Swagger
    @extend_schema(
        auth=[{"BearerAuth": []}],
        parameters=[

            # Allow filtering tasks by their status
            OpenApiParameter(
                name="status",
                description="Filter tasks by status",
                required=False,
                type=str,
                enum=["todo", "in-progress", "done"],
            ),

            # Allow filtering tasks by their priority
            OpenApiParameter(
                name="priority",
                description="Filter tasks by priority",
                required=False,
                type=str,
                enum=["low", "medium", "high"],
            ),

            # Allow selecting the field used to sort tasks
            OpenApiParameter(
                name="sort_by",
                description="Sort tasks by creation date or priority",
                required=False,
                type=str,
                enum=["created_at", "priority"],
            ),

            # Allow selecting the sorting direction
            OpenApiParameter(
                name="sort_order",
                description="Sorting order",
                required=False,
                type=str,
                enum=[
                    "oldest_first",
                    "newest_first",
                    "low_to_high",
                    "high_to_low"
                ],
            ),
        ],
        responses={200: dict, 400: dict}
    )

    # Handle GET requests to list the user's tasks
    def get(self, request):

        # Read filter and sorting parameters from the request URL
        task_status = request.query_params.get("status")
        priority = request.query_params.get("priority")
        sort_by = request.query_params.get("sort_by", "created_at")
        sort_order = request.query_params.get("sort_order", "newest_first")

        # Validate the status filter
        if task_status and task_status not in [
            "todo",
            "in-progress",
            "done"
        ]:
            return Response(
                {"error": "Invalid status filter."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate the priority filter
        if priority and priority not in [
            "low",
            "medium",
            "high"
        ]:
            return Response(
                {"error": "Invalid priority filter."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate the field used for sorting
        if sort_by not in ["created_at", "priority"]:
            return Response(
                {"error": "Invalid sorting field."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate the sorting direction
        if sort_order not in [
            "oldest_first",
            "newest_first",
            "low_to_high",
            "high_to_low"
        ]:
            return Response(
                {"error": "Invalid sorting direction."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get the user's tasks using the selected filters and sorting options
        tasks = get_tasks_by_user(
            request.user.id,
            task_status=task_status,
            priority=priority,
            sort_by=sort_by,
            sort_order=sort_order
        )

        # Create an empty list to store the formatted task information
        result = []

        # Process each task returned from MongoDB
        for task in tasks:

            # Add the task information to the response list
            result.append({
                "id": str(task["_id"]),
                "title": task["title"],
                "description": task["description"],
                "status": task["status"],
                "priority": task["priority"],
                "project_id": task.get("project_id"),
                "assigned_to": task.get("assigned_to"),
            })

        # Return the list of tasks
        return Response({
            "tasks": result
        })


# Handle retrieving, updating, and deleting a specific task
class TaskDetailView(APIView):

    # Allow access only to authenticated users
    permission_classes = [IsAuthenticated]

    # Document the task detail endpoint in Swagger
    @extend_schema(
        auth=[{"BearerAuth": []}],
        responses={200: dict, 404: dict}
    )

    # Handle GET requests to retrieve a task
    def get(self, request, task_id):

        # Find a task that the current user is allowed to access
        task = get_accessible_task_by_id(
            task_id,
            request.user.id
        )

        # Check whether the task exists and is accessible
        if task is None:
            return Response(
                {"error": "Task not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Return the task information
        return Response({
            "id": str(task["_id"]),
            "title": task["title"],
            "description": task["description"],
            "status": task["status"],
            "priority": task["priority"],
            "due_date": task.get("due_date"),
            "project_id": task.get("project_id"),
            "assigned_to": task.get("assigned_to"),
        })

    # Document the task update endpoint in Swagger
    @extend_schema(
        auth=[{"BearerAuth": []}],
        request=TaskSerializer,
        responses={200: dict, 400: dict, 404: dict},
    )

    # Handle PUT requests to update a task
    def put(self, request, task_id):

        # Find the task created by the authenticated user
        task = get_task_by_id(task_id, request.user.id)

        # Check whether the task exists and belongs to the user
        if task is None:
            return Response(
                {"error": "Task not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Create a serializer to validate the updated task data
        serializer = TaskSerializer(data=request.data)

        # Check whether the submitted data is valid
        if serializer.is_valid():

            # Get the validated task data
            task_data = serializer.validated_data

            # Find the project owned by the authenticated user
            project = get_project_by_id(
                task_data["project_id"],
                request.user.id
            )

            # Check whether the project exists and belongs to the user
            if project is None:
                return Response(
                    {"error": "Project not found."},
                    status=status.HTTP_404_NOT_FOUND
                )

            # Get the ID of the user assigned to the task, if provided
            assigned_to = task_data.get("assigned_to")

            # Check whether a user has been assigned to the task
            if assigned_to is not None:

                # Find the assigned user in MongoDB
                assigned_user = get_user_by_id(assigned_to)

                # Check whether the assigned user exists
                if assigned_user is None:
                    return Response(
                        {"error": "Assigned user not found."},
                        status=status.HTTP_404_NOT_FOUND
                    )

                # Create a list of users allowed to receive this task
                # The project owner and its members are included
                allowed_users = [
                    project["owner_id"]
                ] + project.get("members", [])

                # Check whether the assigned user belongs to the project
                if assigned_to not in allowed_users:
                    return Response(
                        {
                            "error": "Assigned user is not a member of this project."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

            # Update the task in MongoDB
            updated_task = update_task(
                task_id,
                request.user.id,
                task_data
            )

            # Return a success response with the updated task information
            return Response({
                "message": "Task updated successfully.",
                "task": {
                    "id": str(updated_task["_id"]),
                    "title": updated_task["title"],
                    "description": updated_task["description"],
                    "status": updated_task["status"],
                    "priority": updated_task["priority"],
                    "project_id": updated_task["project_id"],
                    "assigned_to": updated_task.get("assigned_to"),
                }
            })

        # Return validation errors if the submitted data is invalid
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # Document the task deletion endpoint in Swagger
    @extend_schema(
        auth=[{"BearerAuth": []}],
        responses={200: dict, 404: dict}
    )

    # Handle DELETE requests to remove a task
    def delete(self, request, task_id):

        # Delete the task if it belongs to the authenticated user
        deleted = delete_task(task_id, request.user.id)

        # Check whether the task was found and deleted
        if not deleted:
            return Response(
                {"error": "Task not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Return a success message after deletion
        return Response({
            "message": "Task deleted successfully."
        })


# Handle requests to list all tasks belonging to a project
class ProjectTasksView(APIView):

    # Allow access only to authenticated users
    permission_classes = [IsAuthenticated]

    # Document the project tasks endpoint in Swagger
    @extend_schema(
        auth=[{"BearerAuth": []}],
        responses={200: dict, 404: dict}
    )

    # Handle GET requests to retrieve a project's tasks
    def get(self, request, project_id):

        # Find the project if the user is its owner or a member
        project = get_accessible_project_by_id(
            project_id,
            request.user.id
        )

        # Check whether the project exists and is accessible
        if project is None:
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Get all tasks belonging to the selected project
        tasks = get_tasks_by_project(
            project_id,
            request.user.id
        )

        # Create an empty list to store the formatted task information
        result = []

        # Process each task returned from MongoDB
        for task in tasks:

            # Add the task information to the response list
            result.append({
                "id": str(task["_id"]),
                "title": task["title"],
                "description": task["description"],
                "status": task["status"],
                "priority": task["priority"],
                "project_id": task.get("project_id"),
                "assigned_to": task.get("assigned_to"),
            })

        # Return the project ID and its task list
        return Response({
            "project_id": project_id,
            "tasks": result
        })