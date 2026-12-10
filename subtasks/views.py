from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from drf_spectacular.utils import extend_schema

from .serializers import SubtaskSerializer

from .repository import (
    create_subtask,
    get_subtasks_by_task,
    get_subtask_by_id,
    update_subtask,
    delete_subtask,
)

from tasks.task_repository import get_task_by_id
from tasks.views import (
    get_task_context,
    validate_assigned_user,
)


def format_subtask(subtask):
    """Prepare a subtask document for an API response."""

    return {
        "id": str(subtask["_id"]),
        "task_id": subtask["task_id"],
        "title": subtask["title"],
        "description": subtask.get("description", ""),
        "status": subtask["status"],
        "priority": subtask["priority"],
        "due_date": subtask.get("due_date"),
        "assigned_to": subtask.get("assigned_to"),
        "created_by": subtask.get("created_by"),
    }


class SubtaskListCreateView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Subtasks"],
        auth=[{"BearerAuth": []}],
        request=SubtaskSerializer,
        responses={201: dict, 400: dict, 403: dict, 404: dict}
    )
    def post(self, request, task_id):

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

        if membership["role"] == "viewer":
            return Response(
                {"error": "Viewers cannot create subtasks."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = SubtaskSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        subtask_data = serializer.validated_data

        assignment_error = validate_assigned_user(
            subtask_data.get("assigned_to"),
            project["workspace_id"]
        )

        if assignment_error:
            return Response(
                {"error": assignment_error},
                status=status.HTTP_400_BAD_REQUEST
            )

        subtask_data["task_id"] = task_id
        subtask_data["created_by"] = request.user.id

        subtask = create_subtask(subtask_data)

        return Response(
            {
                "message": "Subtask created successfully.",
                "subtask": format_subtask(subtask)
            },
            status=status.HTTP_201_CREATED
        )

    @extend_schema(
        tags=["Subtasks"],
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

        subtasks = get_subtasks_by_task(task_id)

        return Response({
            "task_id": task_id,
            "subtasks": [
                format_subtask(subtask)
                for subtask in subtasks
            ]
        })


class SubtaskDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def get_subtask_context(self, subtask_id, user_id):

        subtask = get_subtask_by_id(subtask_id)

        if subtask is None:
            return None, None, None

        task = get_task_by_id(subtask["task_id"])

        if task is None:
            return None, None, None

        project, membership = get_task_context(task, user_id)

        if membership is None:
            return None, None, None

        return subtask, task, membership

    @extend_schema(
        tags=["Subtasks"],
        auth=[{"BearerAuth": []}],
        responses={200: dict, 404: dict}
    )
    def get(self, request, subtask_id):

        subtask, task, membership = self.get_subtask_context(
            subtask_id,
            request.user.id
        )

        if subtask is None:
            return Response(
                {"error": "Subtask not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(format_subtask(subtask))

    @extend_schema(
        tags=["Subtasks"],
        auth=[{"BearerAuth": []}],
        request=SubtaskSerializer,
        responses={200: dict, 400: dict, 403: dict, 404: dict}
    )
    def put(self, request, subtask_id):

        subtask, task, membership = self.get_subtask_context(
            subtask_id,
            request.user.id
        )

        if subtask is None:
            return Response(
                {"error": "Subtask not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        role = membership["role"]

        if role == "viewer":
            return Response(
                {"error": "Viewers cannot update subtasks."},
                status=status.HTTP_403_FORBIDDEN
            )

        if role == "member":
            if (
                subtask.get("created_by") != request.user.id
                and subtask.get("assigned_to") != request.user.id
            ):
                return Response(
                    {"error": "You cannot update this subtask."},
                    status=status.HTTP_403_FORBIDDEN
                )

        elif role not in ["owner", "admin"]:
            return Response(
                {"error": "You do not have permission to update subtasks."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = SubtaskSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        subtask_data = serializer.validated_data

        project, membership = get_task_context(
            task,
            request.user.id
        )

        assignment_error = validate_assigned_user(
            subtask_data.get("assigned_to"),
            project["workspace_id"]
        )

        if assignment_error:
            return Response(
                {"error": assignment_error},
                status=status.HTTP_400_BAD_REQUEST
            )

        updated_subtask = update_subtask(
            subtask_id,
            subtask_data
        )

        return Response({
            "message": "Subtask updated successfully.",
            "subtask": format_subtask(updated_subtask)
        })

    @extend_schema(
        tags=["Subtasks"],
        auth=[{"BearerAuth": []}],
        responses={200: dict, 403: dict, 404: dict}
    )
    def delete(self, request, subtask_id):

        subtask, task, membership = self.get_subtask_context(
            subtask_id,
            request.user.id
        )

        if subtask is None:
            return Response(
                {"error": "Subtask not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        role = membership["role"]

        if role in ["owner", "admin"]:
            pass

        elif role == "member":
            assigned_to = subtask.get("assigned_to")

            if (
                subtask.get("created_by") != request.user.id
                or assigned_to not in [None, request.user.id]
            ):
                return Response(
                    {"error": "You cannot delete this subtask."},
                    status=status.HTTP_403_FORBIDDEN
                )

        else:
            return Response(
                {"error": "You do not have permission to delete subtasks."},
                status=status.HTTP_403_FORBIDDEN
            )

        deleted = delete_subtask(subtask_id)

        if not deleted:
            return Response(
                {"error": "Subtask could not be deleted."},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response({
            "message": "Subtask deleted successfully."
        })
