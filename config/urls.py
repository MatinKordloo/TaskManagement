from django.urls import path, include

# Import the views used to generate API documentation
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)


urlpatterns = [
    path("api/accounts/", include("accounts.urls")),
    path("api/tasks/", include("tasks.urls")),
    path("api/subtasks/", include("subtasks.urls")),
    path("api/projects/", include("projects.urls")),
    path("api/workspaces/", include("workspaces.urls")),

    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),

    path(
        "api/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]
