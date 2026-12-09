from datetime import datetime, timezone

from config.mongo import db


workspace_members_collection = db["workspace_members"]


def add_workspace_member(workspace_id, user_id, role="member"):
    now = datetime.now(timezone.utc)

    existing_member = workspace_members_collection.find_one({
        "workspace_id": workspace_id,
        "user_id": user_id
    })

    if existing_member:
        return None

    member_data = {
        "workspace_id": workspace_id,
        "user_id": user_id,
        "role": role,
        "joined_at": now
    }

    result = workspace_members_collection.insert_one(member_data)
    member_data["_id"] = result.inserted_id

    return member_data


def get_workspace_membership(workspace_id, user_id):
    return workspace_members_collection.find_one({
        "workspace_id": workspace_id,
        "user_id": user_id
    })


def get_workspace_members(workspace_id):
    return list(workspace_members_collection.find({
        "workspace_id": workspace_id
    }))


def get_user_workspace_memberships(user_id):
    return list(workspace_members_collection.find({
        "user_id": user_id
    }))


def update_workspace_member_role(workspace_id, user_id, new_role):
    result = workspace_members_collection.update_one(
        {
            "workspace_id": workspace_id,
            "user_id": user_id
        },
        {
            "$set": {
                "role": new_role
            }
        }
    )

    return result.modified_count > 0


def transfer_workspace_member_roles(
    workspace_id,
    current_owner_id,
    new_owner_id
):
    """
    Transfer ownership by updating both members' roles.
    """

    now = datetime.now(timezone.utc)

    result = workspace_members_collection.update_one(
        {
            "workspace_id": workspace_id,
            "user_id": current_owner_id,
            "role": "owner"
        },
        {
            "$set": {
                "role": "admin",
                "updated_at": now
            }
        }
    )

    if result.modified_count != 1:
        return False

    result = workspace_members_collection.update_one(
        {
            "workspace_id": workspace_id,
            "user_id": new_owner_id,
            "role": {"$in": ["admin", "member", "viewer"]}
        },
        {
            "$set": {
                "role": "owner",
                "updated_at": now
            }
        }
    )

    if result.modified_count != 1:
        # Restore the previous owner if the second update fails.
        workspace_members_collection.update_one(
            {
                "workspace_id": workspace_id,
                "user_id": current_owner_id,
                "role": "admin"
            },
            {
                "$set": {
                    "role": "owner"
                }
            }
        )

        return False

    return True


def remove_workspace_member(workspace_id, user_id):
    result = workspace_members_collection.delete_one({
        "workspace_id": workspace_id,
        "user_id": user_id
    })

    return result.deleted_count > 0


def delete_workspace_members(workspace_id):
    result = workspace_members_collection.delete_many({
        "workspace_id": workspace_id
    })

    return result.deleted_count