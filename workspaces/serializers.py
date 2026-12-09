from rest_framework import serializers


class WorkspaceCreateSerializer(serializers.Serializer):
    name = serializers.CharField(
        max_length=100,
        required=True
    )

    description = serializers.CharField(
        required=False,
        allow_blank=True,
        default=""
    )


class WorkspaceUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(
        max_length=100,
        required=True
    )

    description = serializers.CharField(
        required=False,
        allow_blank=True,
        default=""
    )


class WorkspaceMemberAddSerializer(serializers.Serializer):
    email = serializers.EmailField(
        required=True
    )

    role = serializers.ChoiceField(
        choices=["admin", "member", "viewer"],
        required=False,
        default="member"
    )


class WorkspaceMemberRoleSerializer(serializers.Serializer):
    role = serializers.ChoiceField(
        choices=["admin", "member", "viewer"],
        required=True
    )

class WorkspaceOwnershipTransferSerializer(serializers.Serializer):
    new_owner_id = serializers.CharField(
        required=True,
        max_length=100
    )
