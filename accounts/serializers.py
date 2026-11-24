from rest_framework import serializers


# Serializer for validating user registration data
class RegisterSerializer(serializers.Serializer):

    # Accept a username with 3 to 50 characters
    username = serializers.CharField(
        max_length=50,
        min_length=3
    )

    # Validate that the submitted value is a valid email address
    email = serializers.EmailField()

    # Accept a password with at least 8 characters
    # write_only prevents the password from appearing in responses
    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    # Receive the password again to confirm it
    # write_only prevents this value from appearing in responses
    confirm_password = serializers.CharField(
        write_only=True
    )

    # Clean the username by removing extra spaces
    def validate_username(self, value):
        return value.strip()

    # Convert the email to lowercase and remove extra spaces
    def validate_email(self, value):
        return value.lower().strip()

    # Perform validation that involves multiple fields
    def validate(self, data):

        # Check whether the password and confirmation match
        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )

        # Return the validated data
        return data


# Serializer for validating user login data
class LoginSerializer(serializers.Serializer):

    # Validate that the submitted value is a valid email address
    email = serializers.EmailField()

    # Receive the password without including it in API responses
    password = serializers.CharField(
        write_only=True
    )

    # Convert the email to lowercase and remove extra spaces
    def validate_email(self, value):
        return value.lower().strip()