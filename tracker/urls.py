from django.urls import path
from . import views

app_name = "tracker"

urlpatterns = [

    # ---------------- Student ----------------
    path("", views.project_list, name="project_list"),
    path("register/", views.project_register, name="project_register"),
    path("project/<int:pk>/", views.project_detail, name="project_detail"),
    path(
        "project/<int:project_pk>/milestone/",
        views.milestone_upload,
        name="milestone_upload"
    ),

    # ---------------- Admin ----------------
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path(
        "admin/project/<int:project_pk>/allot/",
        views.allot_guide,
        name="allot_guide"
    ),
    path("admin/guides/", views.guide_list, name="guide_list"),
    path("admin/guides/create/", views.guide_create, name="guide_create"),

    # ---------------- Guide ----------------
    path(
        "guide/evaluate/<int:project_pk>/",
        views.guide_evaluation,
        name="guide_evaluation"
    ),

    # ---------------- Coordinator ----------------
    path(
        "coordinator/",
        views.coordinator_dashboard,
        name="coordinator_dashboard"
    ),
    path(
        "coordinator/approve/<int:evaluation_pk>/",
        views.coordinator_approve,
        name="coordinator_approve"
    ),
    path(
        "coordinator/publication/<int:evaluation_pk>/",
        views.publication_update,
        name="publication_update"
    ),

    # ---------------- Export ----------------
    path("export/", views.export_projects_csv, name="export_csv"),

    # ---------------- AJAX ----------------
    path("api/check-title/", views.check_title_ajax, name="check_title_ajax"),
    path("api/seats/", views.get_seat_count_ajax, name="seat_count_ajax"),
]