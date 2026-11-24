from django.urls import path

from .views import (
    ProjectListCreateView,
    ProjectDetailView,
    ProjectMemberView,
)


urlpatterns = [
    path("", ProjectListCreateView.as_view(), name="project-list-create"),

    path(
        "<str:project_id>/members/",
        ProjectMemberView.as_view(),
        name="project-add-member",
    ),

    path(
        "<str:project_id>/",
        ProjectDetailView.as_view(),
        name="project-detail",
    ),
]