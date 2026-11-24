from pymongo.errors import DuplicateKeyError
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from drf_spectacular.utils import extend_schema

from .serializers import RegisterSerializer, LoginSerializer
from .password_manager import hash_password, verify_password
from .user_repository import (
    create_user,
    ensure_user_indexes,
    get_user_by_email
)
from .jwt_manager import generate_tokens


# Handle user registration requests
class RegisterView(APIView):

    # Define the request data and possible responses for Swagger
    @extend_schema(
        request=RegisterSerializer,
        responses={201: dict, 400: dict}
    )
    # Handle POST requests for user registration
    def post(self, request):

        # Create a serializer to validate the registration data
        serializer = RegisterSerializer(data=request.data)

        # Check if the submitted data is valid
        if serializer.is_valid():

            # Get the validated data from the serializer
            data = serializer.validated_data

            try:
                # Make sure the required unique indexes exist in MongoDB
                ensure_user_indexes()

                # Hash the password before saving it to the database
                password_hash = hash_password(data["password"])

                # Create a new user in MongoDB
                user = create_user(
                    username=data["username"],
                    email=data["email"],
                    password_hash=password_hash
                )

                # Return a success response with the new user's information
                return Response(
                    {
                        "message": "User registered successfully.",
                        "user": {
                            "id": str(user["_id"]),
                            "username": user["username"],
                            "email": user["email"]
                        }
                    },
                    status=status.HTTP_201_CREATED
                )

            # Handle errors when the username or email already exists
            except DuplicateKeyError:
                return Response(
                    {
                        "error": "Username or email already exists."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Return validation errors if the submitted data is invalid
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# Handle user login requests
class LoginView(APIView):

    # Define the request data and possible responses for Swagger
    @extend_schema(
        request=LoginSerializer,
        responses={200: dict, 401: dict}
    )
    # Handle POST requests for user login
    def post(self, request):

        # Create a serializer to validate the login data
        serializer = LoginSerializer(data=request.data)

        # Check if the submitted data is valid
        if serializer.is_valid():

            # Get the validated login data
            data = serializer.validated_data

            # Find the user in MongoDB using the email address
            user = get_user_by_email(data["email"])

            # Check if a user with this email exists
            if user is None:
                return Response(
                    {"error": "Invalid email or password."},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            # Check if the submitted password matches the stored password hash
            if not verify_password(
                data["password"],
                user["password"]
            ):
                return Response(
                    {"error": "Invalid email or password."},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            # Check if the user account is active
            if not user.get("is_active", True):
                return Response(
                    {"error": "This account is inactive."},
                    status=status.HTTP_403_FORBIDDEN
                )

            # Generate JWT access and refresh tokens for the user
            tokens = generate_tokens(user["_id"])

            # Return a success response with user information and tokens
            return Response(
                {
                    "message": "Login successful.",
                    "user": {
                        "id": str(user["_id"]),
                        "username": user["username"],
                        "email": user["email"]
                    },
                    "tokens": tokens
                },
                status=status.HTTP_200_OK
            )

        # Return validation errors if the submitted data is invalid
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# Handle requests to view the authenticated user's profile
class ProfileView(APIView):
    """
    Return information about the authenticated user.
    """

    # Allow access only to authenticated users
    permission_classes = [IsAuthenticated]

    # Tell Swagger that this endpoint uses Bearer token authentication
    @extend_schema(auth=[{"BearerAuth": []}])
    # Handle GET requests for the user's profile
    def get(self, request):

        # Return the authenticated user's information
        return Response({
            "message": "Authentication successful.",
            "user": {
                "id": request.user.id,
                "username": request.user.username,
                "email": request.user.email
            }
        })