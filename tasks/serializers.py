# Import serializers from Django REST Framework
from rest_framework import serializers


# Define the fields and validation rules for task data
class TaskSerializer(serializers.Serializer):

    # Task title with a maximum length of 200 characters
    title = serializers.CharField(max_length=200)

    # Task description
    description = serializers.CharField()

    # Task status; defaults to "todo" if no value is provided
    status = serializers.ChoiceField(
        choices=["todo", "in-progress", "done"],
        default="todo"
    )

    # Task priority; defaults to "medium" if no value is provided
    priority = serializers.ChoiceField(
        choices=["low", "medium", "high"],
        default="medium"
    )

    # Optional deadline for completing the task
    # Null is also accepted if no deadline is set
    due_date = serializers.DateTimeField(
        required=False,
        allow_null=True
    )

    # ID of the project this task belongs to
    project_id = serializers.CharField()

    # ID of the user assigned to this task
    # This field is optional and can be null
    assigned_to = serializers.CharField(
        required=False,
        allow_null=True
    )