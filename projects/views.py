from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from drf_spectacular.utils import extend_schema

from .serializers import (
    ProjectCreateSerializer,
    ProjectUpdateSerializer,
)

from .project_repository import (
    create_project,
    get_projects_by_workspace,
    get_project_by_id,
    update_project,
    delete_project,
)

from workspaces.workspace_repository import get_workspace_by_id

from workspaces.member_repository import (
    get_workspace_membership,
    get_user_workspace_memberships,
)


def format_project(project):
    return {
        "id": str(project["_id"]),
        "workspace_id": project["workspace_id"],
        "name": project["name"],
        "description": project.get("description", ""),
        "created_at": project["created_at"].isoformat(),
        "updated_at": project["updated_at"].isoformat(),
    }


class ProjectListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=ProjectCreateSerializer,
        responses={201: dict, 400: dict, 403: dict, 404: dict},
        auth=[{"BearerAuth": []}]
    )
    def post(self, request):
        serializer = ProjectCreateSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        project_data = serializer.validated_data
        workspace_id = project_data["workspace_id"]

        workspace = get_workspace_by_id(workspace_id)

        if workspace is None:
            return Response(
                {"error": "Workspace not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        membership = get_workspace_membership(
            workspace_id,
            request.user.id
        )

        if membership is None:
            return Response(
                {"error": "You are not a member of this workspace."},
                status=status.HTTP_403_FORBIDDEN
            )

        if membership["role"] not in ["owner", "admin"]:
            return Response(
                {"error": "Only workspace owners and admins can create projects."},
                status=status.HTTP_403_FORBIDDEN
            )

        project = create_project(project_data)

        return Response(
            {
                "message": "Project created successfully.",
                "project": format_project(project)
            },
            status=status.HTTP_201_CREATED
        )

    @extend_schema(
        responses={200: dict},
        auth=[{"BearerAuth": []}]
    )
    def get(self, request):
        memberships = get_user_workspace_memberships(request.user.id)

        projects = []

        for membership in memberships:
            workspace_projects = get_projects_by_workspace(
                membership["workspace_id"]
            )

            for project in workspace_projects:
                projects.append(format_project(project))

        return Response({
            "count": len(projects),
            "projects": projects
        })


class ProjectDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_project_and_membership(self, project_id, user_id):
        project = get_project_by_id(project_id)

        if project is None:
            return None, None

        membership = get_workspace_membership(
            project["workspace_id"],
            user_id
        )

        return project, membership

    @extend_schema(
        responses={200: dict, 404: dict},
        auth=[{"BearerAuth": []}]
    )
    def get(self, request, project_id):
        project, membership = self.get_project_and_membership(
            project_id,
            request.user.id
        )

        if project is None or membership is None:
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(format_project(project))

    @extend_schema(
        request=ProjectUpdateSerializer,
        responses={200: dict, 400: dict, 403: dict, 404: dict},
        auth=[{"BearerAuth": []}]
    )
    def put(self, request, project_id):
        project, membership = self.get_project_and_membership(
            project_id,
            request.user.id
        )

        if project is None or membership is None:
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if membership["role"] not in ["owner", "admin"]:
            return Response(
                {"error": "Only workspace owners and admins can update projects."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = ProjectUpdateSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        updated_project = update_project(
            project_id,
            serializer.validated_data
        )

        if updated_project is None:
            return Response(
                {"error": "Project update failed."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response({
            "message": "Project updated successfully.",
            "project": format_project(updated_project)
        })

    @extend_schema(
        responses={200: dict, 403: dict, 404: dict},
        auth=[{"BearerAuth": []}]
    )
    def delete(self, request, project_id):
        project, membership = self.get_project_and_membership(
            project_id,
            request.user.id
        )

        if project is None or membership is None:
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if membership["role"] not in ["owner", "admin"]:
            return Response(
                {"error": "Only workspace owners and admins can delete projects."},
                status=status.HTTP_403_FORBIDDEN
            )

        deleted = delete_project(project_id)

        if not deleted:
            return Response(
                {"error": "Project deletion failed."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response({
            "message": "Project deleted successfully."
        })
