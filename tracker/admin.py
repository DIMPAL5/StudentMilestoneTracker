from django.contrib import admin
from .models import (
    Profile,
    Guide,
    Project,
    Milestone,
    Evaluation,
    Notification,
    MeetingSchedule,
    ActivityLog
)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone", "department")
    list_filter = ("role", "department")


@admin.register(Guide)
class GuideAdmin(admin.ModelAdmin):
    list_display = ("user", "specialization", "max_projects")
    search_fields = ("user__username", "specialization")
    list_filter = ("specialization",)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "domain", "team_leader", "guide", "status")
    search_fields = ("title", "team_leader")
    list_filter = ("domain", "status")


@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = ("project", "stage", "version", "reviewed")
    list_filter = ("stage", "reviewed")


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = (
        "project",
        "guide",
        "guide_rating",
        "coordinator_approval",
        "publication_status",
    )
    list_filter = ("coordinator_approval", "publication_status")


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("user", "message", "is_read", "created_at")


@admin.register(MeetingSchedule)
class MeetingScheduleAdmin(admin.ModelAdmin):
    list_display = ("project", "guide", "meeting_date", "meeting_time")


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("project", "action", "performed_by", "timestamp")