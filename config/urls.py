from django.urls import path, include

# Import the views used to generate API documentation
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)


urlpatterns = [

    # Connect the accounts app URLs to the main project
    path("api/accounts/", include("accounts.urls")),

    # Connect the tasks app URLs to the main project
    path("api/tasks/", include("tasks.urls")),

    # Connect the projects app URLs to the main project
    path("api/projects/", include("projects.urls")),

    # Generate the API schema in OpenAPI format
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),

    # Display API documentation using the Swagger interface
    path(
        "api/openapi/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]