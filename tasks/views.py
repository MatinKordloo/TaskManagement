from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiParameter

from projects.project_repository import (
    get_project_by_id,
    get_accessible_project_by_id,
)

from accounts.user_repository import get_user_by_id

from .serializers import TaskSerializer

from .task_repository import (
    create_task,
    get_tasks_by_user,
    get_tasks_by_project,
    get_task_by_id,
    get_accessible_task_by_id,
    update_task,
    delete_task,
)


class TaskListCreateView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        auth=[{"BearerAuth": []}],
        request=TaskSerializer,
        responses={201: dict, 400: dict, 404: dict},
    )
    def post(self, request):

        serializer = TaskSerializer(data=request.data)

        if serializer.is_valid():

            task_data = serializer.validated_data

            project = get_project_by_id(
                task_data["project_id"],
                request.user.id
            )

            if project is None:
                return Response(
                    {"error": "Project not found."},
                    status=status.HTTP_404_NOT_FOUND
                )

            assigned_to = task_data.get("assigned_to")

            if assigned_to is not None:

                assigned_user = get_user_by_id(assigned_to)

                if assigned_user is None:
                    return Response(
                        {"error": "Assigned user not found."},
                        status=status.HTTP_404_NOT_FOUND
                    )

                allowed_users = [
                    project["owner_id"]
                ] + project.get("members", [])

                if assigned_to not in allowed_users:
                    return Response(
                        {
                            "error": "Assigned user is not a member of this project."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

            task_data["created_by"] = request.user.id

            task = create_task(task_data)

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

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    @extend_schema(
        auth=[{"BearerAuth": []}],
        parameters=[
            OpenApiParameter(
                name="status",
                description="Filter tasks by status",
                required=False,
                type=str,
                enum=["todo", "in-progress", "done"],
            ),
            OpenApiParameter(
                name="priority",
                description="Filter tasks by priority",
                required=False,
                type=str,
                enum=["low", "medium", "high"],
            ),
            OpenApiParameter(
                name="sort_by",
                description="Sort tasks by creation date or priority",
                required=False,
                type=str,
                enum=["created_at", "priority"],
            ),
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
    def get(self, request):

        # Read filter and sorting parameters
        task_status = request.query_params.get("status")
        priority = request.query_params.get("priority")
        sort_by = request.query_params.get("sort_by", "created_at")
        sort_order = request.query_params.get("sort_order", "newest_first")

        # Validate status
        if task_status and task_status not in [
            "todo",
            "in-progress",
            "done"
        ]:
            return Response(
                {"error": "Invalid status filter."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate priority
        if priority and priority not in [
            "low",
            "medium",
            "high"
        ]:
            return Response(
                {"error": "Invalid priority filter."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate sorting field
        if sort_by not in ["created_at", "priority"]:
            return Response(
                {"error": "Invalid sorting field."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate sorting direction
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

        # Get filtered and sorted tasks
        tasks = get_tasks_by_user(
            request.user.id,
            task_status=task_status,
            priority=priority,
            sort_by=sort_by,
            sort_order=sort_order
        )

        result = []

        for task in tasks:
            result.append({
                "id": str(task["_id"]),
                "title": task["title"],
                "description": task["description"],
                "status": task["status"],
                "priority": task["priority"],
                "project_id": task.get("project_id"),
                "assigned_to": task.get("assigned_to"),
            })

        return Response({
            "tasks": result
        })


class TaskDetailView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        auth=[{"BearerAuth": []}],
        responses={200: dict, 404: dict}
    )
    def get(self, request, task_id):

        task = get_accessible_task_by_id(
            task_id,
            request.user.id
        )

        if task is None:
            return Response(
                {"error": "Task not found."},
                status=status.HTTP_404_NOT_FOUND
            )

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

    @extend_schema(
        auth=[{"BearerAuth": []}],
        request=TaskSerializer,
        responses={200: dict, 400: dict, 404: dict},
    )
    def put(self, request, task_id):

        task = get_task_by_id(task_id, request.user.id)

        if task is None:
            return Response(
                {"error": "Task not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = TaskSerializer(data=request.data)

        if serializer.is_valid():

            task_data = serializer.validated_data

            project = get_project_by_id(
                task_data["project_id"],
                request.user.id
            )

            if project is None:
                return Response(
                    {"error": "Project not found."},
                    status=status.HTTP_404_NOT_FOUND
                )

            assigned_to = task_data.get("assigned_to")

            if assigned_to is not None:

                assigned_user = get_user_by_id(assigned_to)

                if assigned_user is None:
                    return Response(
                        {"error": "Assigned user not found."},
                        status=status.HTTP_404_NOT_FOUND
                    )

                allowed_users = [
                    project["owner_id"]
                ] + project.get("members", [])

                if assigned_to not in allowed_users:
                    return Response(
                        {
                            "error": "Assigned user is not a member of this project."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

            updated_task = update_task(
                task_id,
                request.user.id,
                task_data
            )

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

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    @extend_schema(
        auth=[{"BearerAuth": []}],
        responses={200: dict, 404: dict}
    )
    def delete(self, request, task_id):

        deleted = delete_task(task_id, request.user.id)

        if not deleted:
            return Response(
                {"error": "Task not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response({
            "message": "Task deleted successfully."
        })


class ProjectTasksView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        auth=[{"BearerAuth": []}],
        responses={200: dict, 404: dict}
    )
    def get(self, request, project_id):

        project = get_accessible_project_by_id(
            project_id,
            request.user.id
        )

        if project is None:
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        tasks = get_tasks_by_project(
            project_id,
            request.user.id
        )

        result = []

        for task in tasks:
            result.append({
                "id": str(task["_id"]),
                "title": task["title"],
                "description": task["description"],
                "status": task["status"],
                "priority": task["priority"],
                "project_id": task.get("project_id"),
                "assigned_to": task.get("assigned_to"),
            })

        return Response({
            "project_id": project_id,
            "tasks": result
        })