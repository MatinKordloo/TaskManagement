from rest_framework_simplejwt.tokens import RefreshToken


def generate_tokens(user_id):
    """
    Generate JWT access and refresh tokens for a MongoDB user.
    """

    refresh = RefreshToken()

    # Store MongoDB user ID inside the token
    refresh["user_id"] = str(user_id)

    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }