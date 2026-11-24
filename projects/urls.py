# Import path to define URL patterns
from django.urls import path

# Import the views used to handle project requests
from .views import (
    ProjectListCreateView,
    ProjectDetailView,
    ProjectMemberView,
)


# Define the URL patterns for the projects app
urlpatterns = [

    # Create a new project or list the user's projects
    path(
        "",
        ProjectListCreateView.as_view(),
        name="project-list-create"
    ),

    # Add a member to a specific project
    path(
        "<str:project_id>/members/",
        ProjectMemberView.as_view(),
        name="project-add-member",
    ),

    # Retrieve, update, or delete a specific project
    path(
        "<str:project_id>/",
        ProjectDetailView.as_view(),
        name="project-detail",
    ),
]