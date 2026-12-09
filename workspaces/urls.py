from django.urls import path

from workspaces.views import (
    WorkspaceCreateView,
    WorkspaceListView,
    WorkspaceDetailView,
    WorkspaceMemberAddView,
    WorkspaceMemberListView,
    WorkspaceMemberRemoveView,
    WorkspaceMemberRoleUpdateView,
)


urlpatterns = [
    path(
        "",
        WorkspaceCreateView.as_view(),
        name="workspace-create"
    ),

    path(
        "list/",
        WorkspaceListView.as_view(),
        name="workspace-list"
    ),

    path(
        "<str:workspace_id>/",
        WorkspaceDetailView.as_view(),
        name="workspace-detail"
    ),

    path(
        "<str:workspace_id>/members/",
        WorkspaceMemberListView.as_view(),
        name="workspace-member-list"
    ),

    path(
        "<str:workspace_id>/members/add/",
        WorkspaceMemberAddView.as_view(),
        name="workspace-member-add"
    ),

    path(
        "<str:workspace_id>/members/<str:user_id>/",
        WorkspaceMemberRemoveView.as_view(),
        name="workspace-member-remove"
    ),

    path(
        "<str:workspace_id>/members/<str:user_id>/role/",
        WorkspaceMemberRoleUpdateView.as_view(),
        name="workspace-member-role-update"
    ),
]

from workspaces.views import WorkspaceOwnershipTransferView

urlpatterns.append(
    path(
        "<str:workspace_id>/transfer-ownership/",
        WorkspaceOwnershipTransferView.as_view(),
        name="workspace-transfer-ownership"
    )
)
