from accounts.user_repository import get_user_by_email, get_user_by_id

from workspaces.workspace_repository import (
    create_workspace,
    get_workspace_by_id,
    update_workspace,
    delete_workspace,
    transfer_workspace_ownership,
)

from workspaces.member_repository import (
    add_workspace_member,
    get_workspace_membership,
    get_workspace_members,
    remove_workspace_member,
    update_workspace_member_role,
    transfer_workspace_member_roles,
)


def create_workspace_for_user(user_id, name, description=""):
    """Create a workspace and assign its creator as the owner."""

    if not name or not name.strip():
        return None

    workspace_data = {
        "name": name.strip(),
        "description": description.strip(),
        "owner_id": user_id
    }

    workspace = create_workspace(workspace_data)

    if workspace is None:
        return None

    membership = add_workspace_member(
        workspace_id=str(workspace["_id"]),
        user_id=user_id,
        role="owner"
    )

    if membership is None:
        return None

    return workspace


def get_workspace_details(workspace_id, actor_id):
    """Return workspace details to one of its members."""

    workspace = get_workspace_by_id(workspace_id)

    if workspace is None:
        return {"error": "workspace_not_found"}

    membership = get_workspace_membership(workspace_id, actor_id)

    if membership is None:
        return {"error": "permission_denied"}

    return {
        "workspace": workspace,
        "role": membership["role"]
    }


def update_workspace_details(
    workspace_id,
    actor_id,
    name,
    description=""
):
    """Allow workspace owners and admins to update workspace details."""

    workspace = get_workspace_by_id(workspace_id)

    if workspace is None:
        return {"error": "workspace_not_found"}

    membership = get_workspace_membership(workspace_id, actor_id)

    if membership is None:
        return {"error": "permission_denied"}

    if membership["role"] not in ["owner", "admin"]:
        return {"error": "permission_denied"}

    if not name or not name.strip():
        return {"error": "invalid_name"}

    updated_workspace = update_workspace(
        workspace_id,
        {
            "name": name.strip(),
            "description": description.strip()
        }
    )

    if updated_workspace is None:
        return {"error": "update_failed"}

    return {"workspace": updated_workspace}


def delete_workspace_for_user(workspace_id, actor_id):
    """Allow only the workspace owner to delete the workspace."""

    workspace = get_workspace_by_id(workspace_id)

    if workspace is None:
        return {"error": "workspace_not_found"}

    membership = get_workspace_membership(workspace_id, actor_id)

    if membership is None:
        return {"error": "permission_denied"}

    if membership["role"] != "owner":
        return {"error": "owner_only"}

    from workspaces.member_repository import delete_workspace_members

    delete_workspace_members(workspace_id)

    deleted = delete_workspace(workspace_id)

    if not deleted:
        return {"error": "delete_failed"}

    return {"success": True}


def add_member_to_workspace(workspace_id, actor_id, email, role="member"):
    """Add an existing user to a workspace after checking permissions."""

    workspace = get_workspace_by_id(workspace_id)

    if workspace is None:
        return {"error": "workspace_not_found"}

    actor_membership = get_workspace_membership(workspace_id, actor_id)

    if actor_membership is None:
        return {"error": "permission_denied"}

    actor_role = actor_membership["role"]

    if actor_role not in ["owner", "admin"]:
        return {"error": "permission_denied"}

    if role == "admin" and actor_role != "owner":
        return {"error": "owner_only_admin"}

    user = get_user_by_email(email)

    if user is None:
        return {"error": "user_not_found"}

    user_id = str(user["_id"])

    existing_membership = get_workspace_membership(
        workspace_id,
        user_id
    )

    if existing_membership is not None:
        return {"error": "already_member"}

    member = add_workspace_member(
        workspace_id=workspace_id,
        user_id=user_id,
        role=role
    )

    if member is None:
        return {"error": "already_member"}

    return {
        "member": member,
        "user": user
    }


def get_workspace_members_list(workspace_id, actor_id):
    """Return the members of a workspace to one of its members."""

    workspace = get_workspace_by_id(workspace_id)

    if workspace is None:
        return {"error": "workspace_not_found"}

    actor_membership = get_workspace_membership(workspace_id, actor_id)

    if actor_membership is None:
        return {"error": "permission_denied"}

    memberships = get_workspace_members(workspace_id)

    members = []

    for membership in memberships:
        user = get_user_by_id(membership["user_id"])

        if user is None:
            continue

        members.append({
            "user_id": str(user["_id"]),
            "username": user["username"],
            "email": user["email"],
            "role": membership["role"],
            "joined_at": membership["joined_at"].isoformat()
        })

    return {"members": members}


def remove_member_from_workspace(workspace_id, actor_id, target_user_id):
    """Remove a member from a workspace after checking permissions."""

    workspace = get_workspace_by_id(workspace_id)

    if workspace is None:
        return {"error": "workspace_not_found"}

    actor_membership = get_workspace_membership(workspace_id, actor_id)

    if actor_membership is None:
        return {"error": "permission_denied"}

    target_membership = get_workspace_membership(
        workspace_id,
        target_user_id
    )

    if target_membership is None:
        return {"error": "member_not_found"}

    actor_role = actor_membership["role"]
    target_role = target_membership["role"]

    if target_role == "owner":
        return {"error": "cannot_remove_owner"}

    if actor_id == target_user_id:
        return {"error": "cannot_remove_self"}

    if actor_role == "owner":
        pass

    elif actor_role == "admin":
        if target_role not in ["member", "viewer"]:
            return {"error": "admin_cannot_remove_this_role"}

    else:
        return {"error": "permission_denied"}

    removed = remove_workspace_member(workspace_id, target_user_id)

    if not removed:
        return {"error": "member_not_found"}

    return {"success": True}


def change_workspace_member_role(
    workspace_id,
    actor_id,
    target_user_id,
    new_role
):
    """Change a workspace member's role after checking permissions."""

    workspace = get_workspace_by_id(workspace_id)

    if workspace is None:
        return {"error": "workspace_not_found"}

    actor_membership = get_workspace_membership(workspace_id, actor_id)

    if actor_membership is None:
        return {"error": "permission_denied"}

    target_membership = get_workspace_membership(
        workspace_id,
        target_user_id
    )

    if target_membership is None:
        return {"error": "member_not_found"}

    actor_role = actor_membership["role"]
    target_role = target_membership["role"]

    if actor_id == target_user_id:
        return {"error": "cannot_change_self"}

    if target_role == "owner":
        return {"error": "cannot_change_owner"}

    if actor_role == "owner":
        pass

    elif actor_role == "admin":
        if target_role not in ["member", "viewer"]:
            return {"error": "admin_cannot_manage_this_role"}

        if new_role == "admin":
            return {"error": "owner_only_admin"}

    else:
        return {"error": "permission_denied"}

    if target_role == new_role:
        return {"error": "role_unchanged"}

    updated = update_workspace_member_role(
        workspace_id,
        target_user_id,
        new_role
    )

    if not updated:
        return {"error": "update_failed"}

    return {
        "success": True,
        "role": new_role
    }


def transfer_workspace_ownership_for_user(
    workspace_id,
    actor_id,
    new_owner_id
):
    """Transfer workspace ownership to another existing workspace member."""

    workspace = get_workspace_by_id(workspace_id)

    if workspace is None:
        return {"error": "workspace_not_found"}

    actor_membership = get_workspace_membership(
        workspace_id,
        actor_id
    )

    if actor_membership is None:
        return {"error": "permission_denied"}

    if actor_membership["role"] != "owner":
        return {"error": "owner_only"}

    if actor_id == new_owner_id:
        return {"error": "cannot_transfer_to_self"}

    new_owner_membership = get_workspace_membership(
        workspace_id,
        new_owner_id
    )

    if new_owner_membership is None:
        return {"error": "member_not_found"}

    # Update the workspace owner first.
    updated = transfer_workspace_ownership(
        workspace_id,
        new_owner_id
    )

    if not updated:
        return {"error": "transfer_failed"}

    # Update the membership roles.
    roles_updated = transfer_workspace_member_roles(
        workspace_id,
        actor_id,
        new_owner_id
    )

    if not roles_updated:
        # Restore the previous workspace owner if role transfer fails.
        transfer_workspace_ownership(
            workspace_id,
            actor_id
        )

        return {"error": "transfer_failed"}

    return {
        "success": True,
        "new_owner_id": new_owner_id
    }
