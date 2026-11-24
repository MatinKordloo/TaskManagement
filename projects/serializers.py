from rest_framework import serializers


# Serializer for project creation and update
class ProjectSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200)
    description = serializers.CharField(required=False, allow_blank=True)


# Serializer for adding a project member
class ProjectMemberSerializer(serializers.Serializer):
    email = serializers.EmailField()