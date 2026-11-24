from django.urls import path

# Import the views used to handle account-related requests
from .views import RegisterView, LoginView, ProfileView


# Define the URL patterns for the accounts app
urlpatterns = [

    # Handle user registration requests
    path("register/", RegisterView.as_view(), name="register"),

    # Handle user login requests
    path("login/", LoginView.as_view(), name="login"),

    # Display the authenticated user's profile
    path("profile/", ProfileView.as_view(), name="profile"),
]