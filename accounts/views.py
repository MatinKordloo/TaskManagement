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


class RegisterView(APIView):

    @extend_schema(
        request=RegisterSerializer,
        responses={201: dict, 400: dict}
    )
    def post(self, request):

        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():

            data = serializer.validated_data

            try:
                ensure_user_indexes()

                password_hash = hash_password(data["password"])

                user = create_user(
                    username=data["username"],
                    email=data["email"],
                    password_hash=password_hash
                )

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

            except DuplicateKeyError:
                return Response(
                    {
                        "error": "Username or email already exists."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class LoginView(APIView):

    @extend_schema(
        request=LoginSerializer,
        responses={200: dict, 401: dict}
    )
    def post(self, request):

        serializer = LoginSerializer(data=request.data)

        if serializer.is_valid():

            data = serializer.validated_data

            # Find user in MongoDB
            user = get_user_by_email(data["email"])

            if user is None:
                return Response(
                    {"error": "Invalid email or password."},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            # Check password
            if not verify_password(
                data["password"],
                user["password"]
            ):
                return Response(
                    {"error": "Invalid email or password."},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            # Check account status
            if not user.get("is_active", True):
                return Response(
                    {"error": "This account is inactive."},
                    status=status.HTTP_403_FORBIDDEN
                )

            # Generate JWT tokens
            tokens = generate_tokens(user["_id"])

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

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

class ProfileView(APIView):
    """
    Return information about the authenticated user.
    """

    permission_classes = [IsAuthenticated]
    @extend_schema(auth=[{"BearerAuth": []}])
    def get(self, request):

        return Response({
            "message": "Authentication successful.",
            "user": {
                "id": request.user.id,
                "username": request.user.username,
                "email": request.user.email
            }
        })