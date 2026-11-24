# Import serializers from Django REST Framework
from rest_framework import serializers


# Serializer for validating project creation and update data
class ProjectSerializer(serializers.Serializer):

    # Accept a project name with a maximum of 200 characters
    name = serializers.CharField(max_length=200)

    # Accept an optional description
    # The description can also be an empty string
    description = serializers.CharField(
        required=False,
        allow_blank=True
    )


# Serializer for validating project member information
class ProjectMemberSerializer(serializers.Serializer):

    # Accept and validate the email address of the new member
    email = serializers.EmailField()