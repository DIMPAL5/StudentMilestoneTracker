# tracker/models.py
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


# ---------------------------
# Choices
# ---------------------------

DOMAIN_CHOICES = [
    ("AI", "Artificial Intelligence"),
    ("ML", "Machine Learning"),
    ("IOT", "Internet of Things"),
    ("WEB", "Web Development"),
    ("APP", "Mobile App"),
    ("CYBER", "Cyber Security"),
    ("DATA", "Data Science"),
]

PROJECT_STATUS = [
    ("PENDING", "Pending"),
    ("ACTIVE", "Active"),
    ("REVIEW", "Under Review"),
    ("COMPLETED", "Completed"),
]

MILESTONE_STAGES = [
    ("SYNOPSIS", "Synopsis"),
    ("PHASE1", "Phase 1"),
    ("PHASE2", "Phase 2"),
    ("FINAL", "Final Report"),
    ("PUBLICATION", "Publication"),
]

APPROVAL_STATUS = [
    ("PENDING", "Pending"),
    ("APPROVED", "Approved"),
    ("REJECTED", "Rejected"),
]


# ---------------------------
# User Profile / Roles
# ---------------------------

class Profile(models.Model):
    ROLE_CHOICES = [
        ("STUDENT", "Student"),
        ("GUIDE", "Guide"),
        ("COORDINATOR", "Coordinator"),
        ("ADMIN", "Admin"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="STUDENT")
    phone = models.CharField(max_length=15, blank=True, null=True)
    department = models.CharField(max_length=100, default="CSE")

    def __str__(self):
        return f"{self.user.username} - {self.role}"


# ---------------------------
# Guide Model
# ---------------------------

class Guide(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=150)
    max_projects = models.PositiveIntegerField(default=5)

    def __str__(self):
        return self.user.get_full_name() or self.user.username

    @property
    def current_project_count(self):
        return self.projects.count()


# ---------------------------
# Main Project Model
# ---------------------------

class Project(models.Model):
    title = models.CharField(max_length=250, unique=True)
    description = models.TextField()
    domain = models.CharField(max_length=20, choices=DOMAIN_CHOICES)

    team_leader = models.CharField(max_length=100)
    team_leader_email = models.EmailField()
    team_leader_phone = models.CharField(max_length=15)

    team_member_2 = models.CharField(max_length=100, blank=True, null=True)
    team_member_3 = models.CharField(max_length=100, blank=True, null=True)
    team_member_4 = models.CharField(max_length=100, blank=True, null=True)

    guide = models.ForeignKey(
        Guide,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="projects"
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=PROJECT_STATUS,
        default="PENDING"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    github_link = models.URLField(blank=True, null=True)
    demo_link = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.title

    def get_team_members(self):
        members = [
            self.team_leader,
            self.team_member_2,
            self.team_member_3,
            self.team_member_4,
        ]
        return [m for m in members if m]

    @property
    def completion_percentage(self):
        total = 5
        done = self.milestones.filter(is_submitted=True).count()
        return int((done / total) * 100)


# ---------------------------
# Milestone Tracking
# ---------------------------

class Milestone(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="milestones"
    )

    stage = models.CharField(max_length=20, choices=MILESTONE_STAGES)
    file = models.FileField(upload_to="milestones/")
    version = models.PositiveIntegerField(default=1)

    is_submitted = models.BooleanField(default=True)
    reviewed = models.BooleanField(default=False)

    submitted_at = models.DateTimeField(auto_now_add=True)
    remarks = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = ("project", "stage", "version")

    def __str__(self):
        return f"{self.project.title} - {self.stage} v{self.version}"


# ---------------------------
# Evaluation / Marks
# ---------------------------

class Evaluation(models.Model):
    project = models.OneToOneField(Project, on_delete=models.CASCADE)
    guide = models.ForeignKey(
        Guide,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    guide_rating = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        blank=True,
        null=True
    )

    innovation_marks = models.IntegerField(default=0)
    presentation_marks = models.IntegerField(default=0)
    implementation_marks = models.IntegerField(default=0)

    coordinator_approval = models.CharField(
        max_length=20,
        choices=APPROVAL_STATUS,
        default="PENDING"
    )

    publication_status = models.CharField(
        max_length=20,
        choices=APPROVAL_STATUS,
        default="PENDING"
    )

    comments = models.TextField(blank=True, null=True)

    guide_submitted_at = models.DateTimeField(blank=True, null=True)
    coordinator_submitted_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.project.title

    @property
    def total_marks(self):
        return (
            self.innovation_marks +
            self.presentation_marks +
            self.implementation_marks
        )


# ---------------------------
# Notifications
# ---------------------------

class Notification(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notifications"
    )

    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message


# ---------------------------
# Review Meetings
# ---------------------------

class MeetingSchedule(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    guide = models.ForeignKey(Guide, on_delete=models.CASCADE)

    meeting_date = models.DateField()
    meeting_time = models.TimeField()
    meeting_link = models.URLField(blank=True, null=True)
    agenda = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.project.title} - {self.meeting_date}"


# ---------------------------
# Activity Logs
# ---------------------------

class ActivityLog(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    action = models.CharField(max_length=255)
    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.action