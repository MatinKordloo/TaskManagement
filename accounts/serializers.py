from rest_framework import serializers


# Serializer for user registration
class RegisterSerializer(serializers.Serializer):

    username = serializers.CharField(
        max_length=50,
        min_length=3
    )

    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    confirm_password = serializers.CharField(
        write_only=True
    )

    def validate_username(self, value):
        return value.strip()

    def validate_email(self, value):
        return value.lower().strip()

    def validate(self, data):

        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )

        return data


# Serializer for user login
class LoginSerializer(serializers.Serializer):

    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True
    )

    def validate_email(self, value):
        return value.lower().strip()