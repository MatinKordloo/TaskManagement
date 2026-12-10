from django.urls import path

from .views import (
    SubtaskListCreateView,
    SubtaskDetailView,
)


urlpatterns = [
    path(
        "task/<str:task_id>/",
        SubtaskListCreateView.as_view(),
        name="subtask-list-create"
    ),

    path(
        "<str:subtask_id>/",
        SubtaskDetailView.as_view(),
        name="subtask-detail"
    ),
]
