from rest_framework import serializers


class TaskSerializer(serializers.Serializer):

    title = serializers.CharField(max_length=200)

    description = serializers.CharField()

    status = serializers.ChoiceField(
        choices=["todo", "in-progress", "done"],
        default="todo"
    )

    priority = serializers.ChoiceField(
        choices=["low", "medium", "high"],
        default="medium"
    )

    due_date = serializers.DateTimeField(
        required=False,
        allow_null=True
    )

    # ID of the project this task belongs to
    project_id = serializers.CharField()

    # ID of the user assigned to this task
    assigned_to = serializers.CharField(
        required=False,
        allow_null=True
    )