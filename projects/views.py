# Import APIView to create class-based API views
from rest_framework.views import APIView

# Import Response to send API responses
from rest_framework.response import Response

# Import HTTP status codes
from rest_framework import status

# Import permission to allow only authenticated users
from rest_framework.permissions import IsAuthenticated

# Import extend_schema to document API endpoints in Swagger
from drf_spectacular.utils import extend_schema

# Import serializers used to validate project data
from .serializers import ProjectSerializer, ProjectMemberSerializer

# Import functions used to manage projects in MongoDB
from .project_repository import (
    create_project,
    get_projects_by_user,
    get_project_by_id,
    get_accessible_project_by_id,
    update_project,
    delete_project,
    add_project_member,
)

# Import the function used to find users by email
from accounts.user_repository import get_user_by_email


# Handle project creation and project listing
class ProjectListCreateView(APIView):

    # Allow access only to authenticated users
    permission_classes = [IsAuthenticated]

    # Document the project creation endpoint in Swagger
    @extend_schema(
        request=ProjectSerializer,
        responses={201: dict, 400: dict},
        auth=[{"BearerAuth": []}]
    )

    # Handle POST requests to create a new project
    def post(self, request):

        # Create a serializer to validate the submitted project data
        serializer = ProjectSerializer(data=request.data)

        # Check whether the submitted data is valid
        if serializer.is_valid():

            # Get the validated project data
            project_data = serializer.validated_data

            # Set the authenticated user as the project owner
            project_data["owner_id"] = request.user.id

            # Save the new project in MongoDB
            project = create_project(project_data)

            # Return a success response with the created project information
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

        # Return validation errors if the submitted data is invalid
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # Document the project listing endpoint in Swagger
    @extend_schema(
        responses={200: dict},
        auth=[{"BearerAuth": []}]
    )

    # Handle GET requests to list the user's projects
    def get(self, request):

        # Get all projects owned by the authenticated user
        projects = get_projects_by_user(request.user.id)

        # Create an empty list to store formatted project data
        project_list = []

        # Process each project returned from MongoDB
        for project in projects:

            # Add the project's information to the response list
            project_list.append({
                "id": str(project["_id"]),
                "name": project["name"],
                "description": project.get("description", ""),
                "members": project.get("members", []),
                "owner_id": project["owner_id"]
            })

        # Return the list of projects
        return Response({
            "projects": project_list
        })


# Handle retrieving, updating, and deleting a project
class ProjectDetailView(APIView):

    # Allow access only to authenticated users
    permission_classes = [IsAuthenticated]

    # Document the project detail endpoint in Swagger
    @extend_schema(
        responses={200: dict, 404: dict},
        auth=[{"BearerAuth": []}]
    )

    # Handle GET requests to retrieve a project
    def get(self, request, project_id):

        # Find a project that the current user is allowed to access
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

        # Return the project's information
        return Response({
            "id": str(project["_id"]),
            "name": project["name"],
            "description": project.get("description", ""),
            "members": project.get("members", []),
            "owner_id": project["owner_id"]
        })

    # Document the project update endpoint in Swagger
    @extend_schema(
        request=ProjectSerializer,
        responses={200: dict, 400: dict, 404: dict},
        auth=[{"BearerAuth": []}]
    )

    # Handle PUT requests to update a project
    def put(self, request, project_id):

        # Find the project owned by the authenticated user
        project = get_project_by_id(
            project_id,
            request.user.id
        )

        # Check whether the project exists
        if project is None:
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Create a serializer to validate the updated project data
        serializer = ProjectSerializer(data=request.data)

        # Check whether the submitted data is valid
        if serializer.is_valid():

            # Update the project in MongoDB
            updated_project = update_project(
                project_id,
                request.user.id,
                serializer.validated_data
            )

            # Return a success response with the updated project information
            return Response({
                "message": "Project updated successfully.",
                "project": {
                    "id": str(updated_project["_id"]),
                    "name": updated_project["name"],
                    "description": updated_project.get("description", ""),
                    "members": updated_project.get("members", [])
                }
            })

        # Return validation errors if the submitted data is invalid
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # Document the project deletion endpoint in Swagger
    @extend_schema(
        responses={200: dict, 404: dict},
        auth=[{"BearerAuth": []}]
    )

    # Handle DELETE requests to remove a project
    def delete(self, request, project_id):

        # Delete the project if it belongs to the authenticated user
        deleted = delete_project(
            project_id,
            request.user.id
        )

        # Check whether the project was found and deleted
        if not deleted:
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Return a success message after deletion
        return Response({
            "message": "Project deleted successfully."
        })


# Handle adding a member to a project
class ProjectMemberView(APIView):

    # Allow access only to authenticated users
    permission_classes = [IsAuthenticated]

    # Document the add-member endpoint in Swagger
    @extend_schema(
        request=ProjectMemberSerializer,
        responses={200: dict, 400: dict, 404: dict},
        auth=[{"BearerAuth": []}]
    )

    # Handle POST requests to add a project member
    def post(self, request, project_id):

        # Find the project owned by the authenticated user
        project = get_project_by_id(
            project_id,
            request.user.id
        )

        # Check whether the project exists
        if project is None:
            return Response(
                {"error": "Project not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Validate the submitted member information
        serializer = ProjectMemberSerializer(data=request.data)

        # Continue if the submitted data is valid
        if serializer.is_valid():

            # Get the email address from the validated data
            email = serializer.validated_data["email"]

            # Find the user in MongoDB using their email
            member = get_user_by_email(email)

            # Check whether the user exists
            if member is None:
                return Response(
                    {"error": "User not found."},
                    status=status.HTTP_404_NOT_FOUND
                )

            # Convert the member's MongoDB ID to a string
            member_id = str(member["_id"])

            # Prevent the project owner from being added as a member
            if member_id == request.user.id:
                return Response(
                    {"error": "Project owner cannot be added as a member."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Add the selected user to the project's members
            add_project_member(
                project_id,
                request.user.id,
                member_id
            )

            # Return a success response with the new member's information
            return Response({
                "message": "Member added successfully.",
                "member": {
                    "username": member["username"],
                    "email": member["email"]
                }
            })

        # Return validation errors if the submitted data is invalid
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )