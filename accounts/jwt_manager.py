# Import RefreshToken to generate JWT tokens
from rest_framework_simplejwt.tokens import RefreshToken


# Generate access and refresh tokens for a MongoDB user
def generate_tokens(user_id):
    """
    Generate JWT access and refresh tokens for a MongoDB user.
    """

    # Create a new refresh token
    refresh = RefreshToken()

    # Store the MongoDB user ID inside the token payload
    refresh["user_id"] = str(user_id)

    # Return both tokens as strings
    return {
        # Return the refresh token
        "refresh": str(refresh),

        # Generate and return the access token
        "access": str(refresh.access_token),
    }