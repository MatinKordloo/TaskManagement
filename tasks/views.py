from datetime import datetime

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from drf_spectacular.utils import extend_schema, OpenApiParameter

from projects.project_repository import (
    get_project_by_id,
    get_projects_by_workspace,
)

from workspaces.workspace_repository import get_workspace_by_id
from workspaces.member_repository import (
    get_workspace_membership,
    get_user_workspace_memberships,
)

from accounts.user_repository import get_user_by_id

from .serializers import TaskSerializer

from .task_repository import (
    create_task,
    get_tasks_by_project,
    get_task_by_id,
    update_task,
    delete_task,
)


def get_task_context(task, user_id):
    """
    Find the project and workspace membership related to a task.
    """

    project = get_project_by_id(task.get("project_id"))

    if project is None or not project.get("workspace_id"):
        return None, None

    membership = get_workspace_membership(
        project["workspace_id"],
        user_id
    )

    if membership is None:
        return None, None

    return project, membership


def validate_assigned_user(assigned_to, workspace_id):
    """
    Check whether the assigned user exists and belongs to the workspace.
    """

    if assigned_to is None:
        return None

    assigned_user = get_user_by_id(assigned_to)

    if assigned_user is None:
        return "Assigned user not found."

    membership = get_workspace_membership(
        workspace_id,
        assigned_to
    )

    if membership is None:
        return "Assigned user is not a member of this workspace."

    return None


def format_task(task):
    """
    Prepare a task document for an API response.
    """

    return {
        "id": str(task["_id"]),
        "title": task["title"],
        "description": task["description"],
        "status": task["status"],
        "priority": task["priority"],
        "due_date": task.get("due_date"),
        "project_id": task.get("project_id"),
        "assigned_to": task.get("assigned_to"),
    }


class TaskListCreateView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        auth=[{"BearerAuth": []}],
        request=TaskSerializer,
        responses={201: dict, 400: dict, 403: dict, 404: dict}
    )
    def post(self, request):

        serializer = TaskSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        task_data = serializer.validated_data

        project = get_project_by_id(task_data["project_id"])

        if project is None or not project.get("workspace_id"):
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        membership = get_workspace_membership(
            project["workspace_id"],
            request.user.id
        )

        if membership is None:
            return Response(
                {"error": "You are not a member of this workspace."},
                status=status.HTTP_403_FORBIDDEN
            )

        if membership["role"] not in ["owner", "admin", "member"]:
            return Response(
                {"error": "You do not have permission to create tasks."},
                status=status.HTTP_403_FORBIDDEN
            )

        assignment_error = validate_assigned_user(
            task_data.get("assigned_to"),
            project["workspace_id"]
        )

        if assignment_error:
            return Response(
                {"error": assignment_error},
                status=status.HTTP_400_BAD_REQUEST
            )

        task_data["created_by"] = request.user.id

        task = create_task(task_data)

        return Response(
            {
                "message": "Task created successfully.",
                "task": format_task(task)
            },
            status=status.HTTP_201_CREATED
        )

    @extend_schema(
        auth=[{"BearerAuth": []}],
        parameters=[
            OpenApiParameter(
                name="status",
                description="Filter tasks by status",
                required=False,
                type=str,
                enum=["todo", "in-progress", "done"]
            ),
            OpenApiParameter(
                name="priority",
                description="Filter tasks by priority",
                required=False,
                type=str,
                enum=["low", "medium", "high", "critical"]
            ),
            OpenApiParameter(
                name="sort_by",
                description="Sort tasks by creation date or priority",
                required=False,
                type=str,
                enum=["created_at", "priority"]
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
                ]
            ),
        ],
        responses={200: dict, 400: dict}
    )
    def get(self, request):

        task_status = request.query_params.get("status")
        priority = request.query_params.get("priority")
        sort_by = request.query_params.get("sort_by", "created_at")
        sort_order = request.query_params.get("sort_order", "newest_first")

        if task_status and task_status not in [
            "todo", "in-progress", "done"
        ]:
            return Response(
                {"error": "Invalid status filter."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if priority and priority not in [
            "low", "medium", "high", "critical"
        ]:
            return Response(
                {"error": "Invalid priority filter."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if sort_by not in ["created_at", "priority"]:
            return Response(
                {"error": "Invalid sorting field."},
                status=status.HTTP_400_BAD_REQUEST
            )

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

        memberships = get_user_workspace_memberships(request.user.id)

        tasks = []

        for membership in memberships:

            workspace_id = membership["workspace_id"]

            workspace = get_workspace_by_id(workspace_id)

            if workspace is None:
                continue

            projects = get_projects_by_workspace(workspace_id)

            for project in projects:

                project_id = str(project["_id"])

                project_tasks = get_tasks_by_project(project_id)

                for task in project_tasks:

                    if task_status and task.get("status") != task_status:
                        continue

                    if priority and task.get("priority") != priority:
                        continue

                    tasks.append(task)

        if sort_by == "priority":

            priority_order = {
                "critical": 4,
                "high": 3,
                "medium": 2,
                "low": 1
            }

            tasks.sort(
                key=lambda task: priority_order.get(
                    task.get("priority"),
                    0
                ),
                reverse=(sort_order == "high_to_low")
            )

        else:

            tasks.sort(
                key=lambda task: task.get("created_at") or datetime.min,
                reverse=(sort_order != "oldest_first")
            )

        return Response({
            "tasks": [format_task(task) for task in tasks]
        })


class TaskDetailView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        auth=[{"BearerAuth": []}],
        responses={200: dict, 404: dict}
    )
    def get(self, request, task_id):

        task = get_task_by_id(task_id)

        if task is None:
            return Response(
                {"error": "Task not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        project, membership = get_task_context(
            task,
            request.user.id
        )

        if membership is None:
            return Response(
                {"error": "Task not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(format_task(task))

    @extend_schema(
        auth=[{"BearerAuth": []}],
        request=TaskSerializer,
        responses={200: dict, 400: dict, 403: dict, 404: dict}
    )
    def put(self, request, task_id):

        task = get_task_by_id(task_id)

        if task is None:
            return Response(
                {"error": "Task not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        current_project, membership = get_task_context(
            task,
            request.user.id
        )

        if membership is None:
            return Response(
                {"error": "Task not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        role = membership["role"]

        if role == "viewer":
            return Response(
                {"error": "Viewers cannot update tasks."},
                status=status.HTTP_403_FORBIDDEN
            )

        if role == "member":
            if (
                task.get("created_by") != request.user.id
                and task.get("assigned_to") != request.user.id
            ):
                return Response(
                    {"error": "You cannot update this task."},
                    status=status.HTTP_403_FORBIDDEN
                )

        elif role not in ["owner", "admin"]:
            return Response(
                {"error": "You do not have permission to update tasks."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = TaskSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        task_data = serializer.validated_data

        project = get_project_by_id(task_data["project_id"])

        if project is None or not project.get("workspace_id"):
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if (
            role == "member"
            and project["workspace_id"] != current_project["workspace_id"]
        ):
            return Response(
                {"error": "Members cannot move tasks to another workspace."},
                status=status.HTTP_403_FORBIDDEN
            )

        target_membership = get_workspace_membership(
            project["workspace_id"],
            request.user.id
        )

        if target_membership is None:
            return Response(
                {"error": "You are not a member of the target workspace."},
                status=status.HTTP_403_FORBIDDEN
            )

        assignment_error = validate_assigned_user(
            task_data.get("assigned_to"),
            project["workspace_id"]
        )

        if assignment_error:
            return Response(
                {"error": assignment_error},
                status=status.HTTP_400_BAD_REQUEST
            )

        updated_task = update_task(task_id, task_data)

        return Response({
            "message": "Task updated successfully.",
            "task": format_task(updated_task)
        })

    @extend_schema(
        auth=[{"BearerAuth": []}],
        responses={200: dict, 403: dict, 404: dict}
    )
    def delete(self, request, task_id):

        task = get_task_by_id(task_id)

        if task is None:
            return Response(
                {"error": "Task not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        project, membership = get_task_context(
            task,
            request.user.id
        )

        if membership is None:
            return Response(
                {"error": "Task not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        role = membership["role"]

        if role in ["owner", "admin"]:
            pass

        elif role == "member":

            assigned_to = task.get("assigned_to")

            if (
                task.get("created_by") != request.user.id
                or assigned_to not in [None, request.user.id]
            ):
                return Response(
                    {"error": "You cannot delete this task."},
                    status=status.HTTP_403_FORBIDDEN
                )

        else:
            return Response(
                {"error": "You do not have permission to delete tasks."},
                status=status.HTTP_403_FORBIDDEN
            )

        deleted = delete_task(task_id)

        if not deleted:
            return Response(
                {"error": "Task could not be deleted."},
                status=status.HTTP_404_NOT_FOUND
            )

        from subtasks.repository import delete_subtasks_by_task

        delete_subtasks_by_task(task_id)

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

        project = get_project_by_id(project_id)

        if project is None or not project.get("workspace_id"):
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        membership = get_workspace_membership(
            project["workspace_id"],
            request.user.id
        )

        if membership is None:
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        tasks = get_tasks_by_project(project_id)

        return Response({
            "project_id": project_id,
            "tasks": [format_task(task) for task in tasks]
        })
