from django.urls import path
from . import views

app_name = 'projects'

urlpatterns = [
    path('', views.landing_page, name='landing'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    # Student specific
    path('team/create/', views.create_team, name='create_team'),
    path('team/join/<int:team_id>/', views.request_join_team, name='request_join_team'),
    path('team/requests/handle/<int:req_id>/<str:action>/', views.handle_join_request, name='handle_join_request'),
    path('milestone/upload/<str:stage>/', views.upload_milestone, name='upload_milestone'),
    
    # Guide specific
    path('guide/team/<int:team_id>/', views.guide_team_detail, name='guide_team_detail'),
    path('guide/marks/submit/<int:team_id>/<int:student_id>/', views.submit_marks, name='submit_marks'),
    
    # Admin specific
    path('dashboard/handle-coordinator/<int:coord_id>/<str:action>/', views.admin_handle_coordinator, name='admin_handle_coordinator'),

    # Coordinator specific
    path('coordinator/allocate-guide/<int:team_id>/', views.allocate_guide, name='allocate_guide'),
    path('coordinator/deadline/set/', views.set_deadline, name='set_deadline'),
    
    # New Unified Features
    path('student/contribution/add/', views.add_contribution, name='add_contribution'),
    path('student/milestone/upload-dynamic/', views.upload_milestone_dynamic, name='upload_milestone_dynamic'),
    path('certificate/download/<int:team_id>/', views.download_certificate, name='download_certificate'),
]
