# Import path to define URL patterns
from django.urls import path

# Import the views used to handle task requests
from .views import (
    TaskListCreateView,
    TaskDetailView,
    ProjectTasksView,
)


# Define the URL patterns for the tasks app
urlpatterns = [

    # Create a new task or list the user's tasks
    path(
        "",
        TaskListCreateView.as_view(),
        name="task-list-create"
    ),

    # List all tasks belonging to a specific project
    path(
        "project/<str:project_id>/",
        ProjectTasksView.as_view(),
        name="project-tasks",
    ),

    # Retrieve, update, or delete a specific task
    path(
        "<str:task_id>/",
        TaskDetailView.as_view(),
        name="task-detail"
    ),
]