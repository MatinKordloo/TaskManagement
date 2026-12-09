from rest_framework import serializers


class TaskSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=200)

    description = serializers.CharField()

    status = serializers.ChoiceField(
        choices=["todo", "in-progress", "done"],
        default="todo"
    )

    priority = serializers.ChoiceField(
        choices=["low", "medium", "high", "critical"],
        default="medium"
    )

    due_date = serializers.DateTimeField(
        required=False,
        allow_null=True
    )

    project_id = serializers.CharField()

    assigned_to = serializers.CharField(
        required=False,
        allow_null=True
    )
