from rest_framework import serializers


class SubtaskSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=200)

    description = serializers.CharField(
        required=False,
        allow_blank=True,
        default=""
    )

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

    assigned_to = serializers.CharField(
        required=False,
        allow_null=True
    )
