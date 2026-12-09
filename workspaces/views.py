from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema

from workspaces.workspace_service import (
    create_workspace_for_user,
    get_workspace_details,
    update_workspace_details,
    delete_workspace_for_user,
    add_member_to_workspace,
    get_workspace_members_list,
    remove_member_from_workspace,
    change_workspace_member_role,
    transfer_workspace_ownership_for_user,
)

from workspaces.workspace_repository import get_user_workspaces

from workspaces.serializers import (
    WorkspaceCreateSerializer,
    WorkspaceUpdateSerializer,
    WorkspaceMemberAddSerializer,
    WorkspaceMemberRoleSerializer,
    WorkspaceOwnershipTransferSerializer,
)


class WorkspaceCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=WorkspaceCreateSerializer,
        responses={201: dict}
    )
    def post(self, request):
        serializer = WorkspaceCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        workspace = create_workspace_for_user(
            user_id=request.user.id,
            name=serializer.validated_data["name"],
            description=serializer.validated_data.get("description", "")
        )

        if workspace is None:
            return Response(
                {"error": "Workspace could not be created."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            {
                "message": "Workspace created successfully.",
                "workspace": {
                    "id": str(workspace["_id"]),
                    "name": workspace["name"],
                    "description": workspace["description"],
                    "owner_id": workspace["owner_id"]
                }
            },
            status=status.HTTP_201_CREATED
        )


class WorkspaceListView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request):
        workspaces = get_user_workspaces(request.user.id)

        workspace_list = [
            {
                "id": str(workspace["_id"]),
                "name": workspace["name"],
                "description": workspace.get("description", ""),
                "owner_id": workspace["owner_id"]
            }
            for workspace in workspaces
        ]

        return Response(
            {
                "count": len(workspace_list),
                "workspaces": workspace_list
            },
            status=status.HTTP_200_OK
        )


class WorkspaceDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request, workspace_id):
        result = get_workspace_details(
            workspace_id=workspace_id,
            actor_id=request.user.id
        )

        if "error" in result:
            if result["error"] == "workspace_not_found":
                return Response(
                    {"error": "Workspace not found."},
                    status=status.HTTP_404_NOT_FOUND
                )

            return Response(
                {"error": "You are not a member of this workspace."},
                status=status.HTTP_403_FORBIDDEN
            )

        workspace = result["workspace"]

        return Response(
            {
                "id": str(workspace["_id"]),
                "name": workspace["name"],
                "description": workspace.get("description", ""),
                "owner_id": workspace["owner_id"],
                "role": result["role"],
                "created_at": workspace["created_at"].isoformat(),
                "updated_at": workspace["updated_at"].isoformat()
            },
            status=status.HTTP_200_OK
        )

    @extend_schema(
        request=WorkspaceUpdateSerializer,
        responses={200: dict}
    )
    def put(self, request, workspace_id):
        serializer = WorkspaceUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = update_workspace_details(
            workspace_id=workspace_id,
            actor_id=request.user.id,
            name=serializer.validated_data["name"],
            description=serializer.validated_data.get("description", "")
        )

        if "error" in result:
            error_responses = {
                "workspace_not_found": (
                    "Workspace not found.",
                    status.HTTP_404_NOT_FOUND
                ),
                "permission_denied": (
                    "You do not have permission to update this workspace.",
                    status.HTTP_403_FORBIDDEN
                ),
                "invalid_name": (
                    "Workspace name cannot be empty.",
                    status.HTTP_400_BAD_REQUEST
                ),
                "update_failed": (
                    "Workspace could not be updated.",
                    status.HTTP_400_BAD_REQUEST
                )
            }

            message, response_status = error_responses[result["error"]]

            return Response(
                {"error": message},
                status=response_status
            )

        workspace = result["workspace"]

        return Response(
            {
                "message": "Workspace updated successfully.",
                "workspace": {
                    "id": str(workspace["_id"]),
                    "name": workspace["name"],
                    "description": workspace.get("description", ""),
                    "owner_id": workspace["owner_id"]
                }
            },
            status=status.HTTP_200_OK
        )

    @extend_schema(responses={200: dict})
    def delete(self, request, workspace_id):
        result = delete_workspace_for_user(
            workspace_id=workspace_id,
            actor_id=request.user.id
        )

        if "error" in result:
            error_responses = {
                "workspace_not_found": (
                    "Workspace not found.",
                    status.HTTP_404_NOT_FOUND
                ),
                "permission_denied": (
                    "You are not a member of this workspace.",
                    status.HTTP_403_FORBIDDEN
                ),
                "owner_only": (
                    "Only the workspace owner can delete this workspace.",
                    status.HTTP_403_FORBIDDEN
                ),
                "delete_failed": (
                    "Workspace could not be deleted.",
                    status.HTTP_400_BAD_REQUEST
                )
            }

            message, response_status = error_responses[result["error"]]

            return Response(
                {"error": message},
                status=response_status
            )

        return Response(
            {"message": "Workspace deleted successfully."},
            status=status.HTTP_200_OK
        )


class WorkspaceMemberAddView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=WorkspaceMemberAddSerializer,
        responses={201: dict}
    )
    def post(self, request, workspace_id):
        serializer = WorkspaceMemberAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = add_member_to_workspace(
            workspace_id=workspace_id,
            actor_id=request.user.id,
            email=serializer.validated_data["email"],
            role=serializer.validated_data["role"]
        )

        error_responses = {
            "workspace_not_found": (
                "Workspace not found.",
                status.HTTP_404_NOT_FOUND
            ),
            "permission_denied": (
                "You do not have permission to add members.",
                status.HTTP_403_FORBIDDEN
            ),
            "owner_only_admin": (
                "Only the workspace owner can assign the admin role.",
                status.HTTP_403_FORBIDDEN
            ),
            "user_not_found": (
                "No registered user was found with this email. The user must register first.",
                status.HTTP_404_NOT_FOUND
            ),
            "already_member": (
                "This user is already a member of the workspace.",
                status.HTTP_409_CONFLICT
            ),
        }

        if "error" in result:
            message, response_status = error_responses[result["error"]]

            return Response(
                {"error": message},
                status=response_status
            )

        member = result["member"]
        user = result["user"]

        return Response(
            {
                "message": "Member added successfully.",
                "member": {
                    "id": str(member["_id"]),
                    "user_id": str(user["_id"]),
                    "username": user["username"],
                    "email": user["email"],
                    "role": member["role"]
                }
            },
            status=status.HTTP_201_CREATED
        )


class WorkspaceMemberListView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request, workspace_id):
        result = get_workspace_members_list(
            workspace_id=workspace_id,
            actor_id=request.user.id
        )

        if "error" in result:
            if result["error"] == "workspace_not_found":
                return Response(
                    {"error": "Workspace not found."},
                    status=status.HTTP_404_NOT_FOUND
                )

            return Response(
                {"error": "You are not a member of this workspace."},
                status=status.HTTP_403_FORBIDDEN
            )

        return Response(
            {
                "count": len(result["members"]),
                "members": result["members"]
            },
            status=status.HTTP_200_OK
        )


class WorkspaceMemberRemoveView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: dict})
    def delete(self, request, workspace_id, user_id):
        result = remove_member_from_workspace(
            workspace_id=workspace_id,
            actor_id=request.user.id,
            target_user_id=user_id
        )

        error_responses = {
            "workspace_not_found": (
                "Workspace not found.",
                status.HTTP_404_NOT_FOUND
            ),
            "permission_denied": (
                "You do not have permission to remove members.",
                status.HTTP_403_FORBIDDEN
            ),
            "member_not_found": (
                "Member not found in this workspace.",
                status.HTTP_404_NOT_FOUND
            ),
            "cannot_remove_owner": (
                "The workspace owner cannot be removed.",
                status.HTTP_403_FORBIDDEN
            ),
            "cannot_remove_self": (
                "You cannot remove yourself using this endpoint.",
                status.HTTP_403_FORBIDDEN
            ),
            "admin_cannot_remove_this_role": (
                "Admins can only remove members and viewers.",
                status.HTTP_403_FORBIDDEN
            ),
        }

        if "error" in result:
            message, response_status = error_responses[result["error"]]

            return Response(
                {"error": message},
                status=response_status
            )

        return Response(
            {"message": "Member removed successfully."},
            status=status.HTTP_200_OK
        )


class WorkspaceMemberRoleUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=WorkspaceMemberRoleSerializer,
        responses={200: dict}
    )
    def patch(self, request, workspace_id, user_id):
        serializer = WorkspaceMemberRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = change_workspace_member_role(
            workspace_id=workspace_id,
            actor_id=request.user.id,
            target_user_id=user_id,
            new_role=serializer.validated_data["role"]
        )

        error_responses = {
            "workspace_not_found": (
                "Workspace not found.",
                status.HTTP_404_NOT_FOUND
            ),
            "permission_denied": (
                "You do not have permission to change member roles.",
                status.HTTP_403_FORBIDDEN
            ),
            "member_not_found": (
                "Member not found in this workspace.",
                status.HTTP_404_NOT_FOUND
            ),
            "cannot_change_self": (
                "You cannot change your own role.",
                status.HTTP_403_FORBIDDEN
            ),
            "cannot_change_owner": (
                "The workspace owner's role cannot be changed.",
                status.HTTP_403_FORBIDDEN
            ),
            "admin_cannot_manage_this_role": (
                "Admins cannot change the role of another admin.",
                status.HTTP_403_FORBIDDEN
            ),
            "owner_only_admin": (
                "Only the workspace owner can assign the admin role.",
                status.HTTP_403_FORBIDDEN
            ),
            "role_unchanged": (
                "The member already has this role.",
                status.HTTP_400_BAD_REQUEST
            ),
            "update_failed": (
                "The member role could not be updated.",
                status.HTTP_400_BAD_REQUEST
            ),
        }

        if "error" in result:
            message, response_status = error_responses[result["error"]]

            return Response(
                {"error": message},
                status=response_status
            )

        return Response(
            {
                "message": "Member role updated successfully.",
                "user_id": user_id,
                "role": result["role"]
            },
            status=status.HTTP_200_OK
        )

class WorkspaceOwnershipTransferView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=WorkspaceOwnershipTransferSerializer,
        responses={200: dict}
    )
    def post(self, request, workspace_id):
        serializer = WorkspaceOwnershipTransferSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        result = transfer_workspace_ownership_for_user(
            workspace_id=workspace_id,
            actor_id=request.user.id,
            new_owner_id=serializer.validated_data["new_owner_id"]
        )

        error_responses = {
            "workspace_not_found": (
                "Workspace not found.",
                status.HTTP_404_NOT_FOUND
            ),
            "permission_denied": (
                "You are not a member of this workspace.",
                status.HTTP_403_FORBIDDEN
            ),
            "owner_only": (
                "Only the workspace owner can transfer ownership.",
                status.HTTP_403_FORBIDDEN
            ),
            "cannot_transfer_to_self": (
                "You cannot transfer ownership to yourself.",
                status.HTTP_400_BAD_REQUEST
            ),
            "member_not_found": (
                "The new owner must already be a workspace member.",
                status.HTTP_404_NOT_FOUND
            ),
            "transfer_failed": (
                "Workspace ownership transfer failed.",
                status.HTTP_400_BAD_REQUEST
            )
        }

        if "error" in result:
            message, response_status = error_responses[result["error"]]

            return Response(
                {"error": message},
                status=response_status
            )

        return Response(
            {
                "message": "Workspace ownership transferred successfully.",
                "new_owner_id": result["new_owner_id"]
            },
            status=status.HTTP_200_OK
        )
