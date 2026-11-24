# Import the base class for custom authentication
from rest_framework.authentication import BaseAuthentication

# Import the exception used when authentication fails
from rest_framework.exceptions import AuthenticationFailed

# Import AccessToken to validate JWT access tokens
from rest_framework_simplejwt.tokens import AccessToken

# Import the function used to find users in MongoDB
from .user_repository import get_user_by_id


# Represent a user stored in MongoDB as a Python object
class MongoUser:
    """
    Represents a user stored in MongoDB.
    """

    def __init__(self, user_data):

        # Get the user's MongoDB ID and convert it to a string
        self.id = str(user_data["_id"])

        # Store the user's username
        self.username = user_data["username"]

        # Store the user's email address
        self.email = user_data["email"]

        # Store the account status (active by default)
        self.is_active = user_data.get("is_active", True)

    # Tell Django REST Framework that this user is authenticated
    @property
    def is_authenticated(self):
        return True


# Authenticate users using JWT access tokens and MongoDB
class MongoJWTAuthentication(BaseAuthentication):
    """
    Authenticate users using JWT access tokens and MongoDB.
    """

    # Perform authentication for an incoming API request
    def authenticate(self, request):

        # Get the Authorization header from the request
        auth_header = request.headers.get("Authorization")

        # If there is no Authorization header, skip this authentication class
        if not auth_header:
            return None

        # Split the header into separate parts
        parts = auth_header.split()

        # Check that the header contains exactly two parts
        # The first part must be the word "Bearer"
        if len(parts) != 2 or parts[0].lower() != "bearer":
            raise AuthenticationFailed(
                "Invalid token format. Use: Bearer <token>"
            )

        # Get the token value from the second part
        token = parts[1]

        try:
            # Validate the access token and check its expiration
            access_token = AccessToken(token)

            # Get the MongoDB user ID stored inside the token
            user_id = access_token["user_id"]

        except Exception:
            # Reject the request if the token is invalid or expired
            raise AuthenticationFailed("Invalid or expired token.")

        # Find the user in MongoDB using the ID from the token
        user_data = get_user_by_id(user_id)

        # Reject the request if the user does not exist
        if user_data is None:
            raise AuthenticationFailed("User not found.")

        # Reject the request if the user account is inactive
        if not user_data.get("is_active", True):
            raise AuthenticationFailed("User account is inactive.")

        # Create a Python user object from the MongoDB data
        user = MongoUser(user_data)

        # Return the authenticated user and the original token
        return (user, token)