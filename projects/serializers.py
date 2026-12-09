from rest_framework import serializers


class ProjectCreateSerializer(serializers.Serializer):
    workspace_id = serializers.CharField(max_length=24)
    name = serializers.CharField(max_length=200)
    description = serializers.CharField(
        required=False,
        allow_blank=True,
        default=""
    )


class ProjectUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200)
    description = serializers.CharField(
        required=False,
        allow_blank=True,
        default=""
    )
