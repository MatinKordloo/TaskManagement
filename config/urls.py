from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)


urlpatterns = [
    # API endpoints
    path("api/accounts/", include("accounts.urls")),
    path("api/tasks/", include("tasks.urls")),
    path("api/projects/", include("projects.urls")),

    # Swagger documentation
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]