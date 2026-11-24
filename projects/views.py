from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from drf_spectacular.utils import extend_schema

from .serializers import ProjectSerializer, ProjectMemberSerializer

from .project_repository import (
    create_project,
    get_projects_by_user,
    get_project_by_id,
    get_accessible_project_by_id,
    update_project,
    delete_project,
    add_project_member,
)

from accounts.user_repository import get_user_by_email


# Create a new project and list user's projects
class ProjectListCreateView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=ProjectSerializer,
        responses={201: dict, 400: dict},
        auth=[{"BearerAuth": []}]
    )
    def post(self, request):

        serializer = ProjectSerializer(data=request.data)

        if serializer.is_valid():

            project_data = serializer.validated_data
            project_data["owner_id"] = request.user.id

            project = create_project(project_data)

            return Response(
                {
                    "message": "Project created successfully.",
                    "project": {
                        "id": str(project["_id"]),
                        "name": project["name"],
                        "description": project.get("description", ""),
                        "members": project.get("members", [])
                    }
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    @extend_schema(
        responses={200: dict},
        auth=[{"BearerAuth": []}]
    )
    def get(self, request):

        projects = get_projects_by_user(request.user.id)

        project_list = []

        for project in projects:

            project_list.append({
                "id": str(project["_id"]),
                "name": project["name"],
                "description": project.get("description", ""),
                "members": project.get("members", []),
                "owner_id": project["owner_id"]
            })

        return Response({
            "projects": project_list
        })


# Retrieve, update, and delete a project
class ProjectDetailView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses={200: dict, 404: dict},
        auth=[{"BearerAuth": []}]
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

        return Response({
            "id": str(project["_id"]),
            "name": project["name"],
            "description": project.get("description", ""),
            "members": project.get("members", []),
            "owner_id": project["owner_id"]
        })

    @extend_schema(
        request=ProjectSerializer,
        responses={200: dict, 400: dict, 404: dict},
        auth=[{"BearerAuth": []}]
    )
    def put(self, request, project_id):

        project = get_project_by_id(
            project_id,
            request.user.id
        )

        if project is None:
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = ProjectSerializer(data=request.data)

        if serializer.is_valid():

            updated_project = update_project(
                project_id,
                request.user.id,
                serializer.validated_data
            )

            return Response({
                "message": "Project updated successfully.",
                "project": {
                    "id": str(updated_project["_id"]),
                    "name": updated_project["name"],
                    "description": updated_project.get("description", ""),
                    "members": updated_project.get("members", [])
                }
            })

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    @extend_schema(
        responses={200: dict, 404: dict},
        auth=[{"BearerAuth": []}]
    )
    def delete(self, request, project_id):

        deleted = delete_project(
            project_id,
            request.user.id
        )

        if not deleted:
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response({
            "message": "Project deleted successfully."
        })


# Add a member to a project
class ProjectMemberView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=ProjectMemberSerializer,
        responses={200: dict, 400: dict, 404: dict},
        auth=[{"BearerAuth": []}]
    )
    def post(self, request, project_id):

        project = get_project_by_id(
            project_id,
            request.user.id
        )

        if project is None:
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = ProjectMemberSerializer(data=request.data)

        if serializer.is_valid():

            email = serializer.validated_data["email"]
            member = get_user_by_email(email)

            if member is None:
                return Response(
                    {"error": "User not found."},
                    status=status.HTTP_404_NOT_FOUND
                )

            member_id = str(member["_id"])

            if member_id == request.user.id:
                return Response(
                    {"error": "Project owner cannot be added as a member."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            add_project_member(
                project_id,
                request.user.id,
                member_id
            )

            return Response({
                "message": "Member added successfully.",
                "member": {
                    "username": member["username"],
                    "email": member["email"]
                }
            })

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )