from django.urls import path

from .views import (
    TaskListCreateView,
    TaskDetailView,
    ProjectTasksView,
)


urlpatterns = [

    path(
        "",
        TaskListCreateView.as_view(),
        name="task-list-create"
    ),

    path(
        "project/<str:project_id>/",
        ProjectTasksView.as_view(),
        name="project-tasks"
    ),

    path(
        "<str:task_id>/",
        TaskDetailView.as_view(),
        name="task-detail"
    ),
]
