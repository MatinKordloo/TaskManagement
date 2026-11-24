from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import AccessToken

from .user_repository import get_user_by_id


class MongoUser:
    """
    Represents a user stored in MongoDB.
    """

    def __init__(self, user_data):
        self.id = str(user_data["_id"])
        self.username = user_data["username"]
        self.email = user_data["email"]
        self.is_active = user_data.get("is_active", True)

    @property
    def is_authenticated(self):
        return True


class MongoJWTAuthentication(BaseAuthentication):
    """
    Authenticate users using JWT access tokens and MongoDB.
    """

    def authenticate(self, request):

        # Get the Authorization header
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return None

        # Check token format
        parts = auth_header.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            raise AuthenticationFailed(
                "Invalid token format. Use: Bearer <token>"
            )

        token = parts[1]

        try:
            # Validate the access token
            access_token = AccessToken(token)

            # Get MongoDB user ID from token
            user_id = access_token["user_id"]

        except Exception:
            raise AuthenticationFailed("Invalid or expired token.")

        # Find user in MongoDB
        user_data = get_user_by_id(user_id)

        if user_data is None:
            raise AuthenticationFailed("User not found.")

        if not user_data.get("is_active", True):
            raise AuthenticationFailed("User account is inactive.")

        # Create user object
        user = MongoUser(user_data)

        return (user, token)