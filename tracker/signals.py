# Signals for tracker app - Student Project & Milestone Tracker
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Project, Milestone, Evaluation


@receiver(post_save, sender=Project)
def notify_on_project_creation(sender, instance, created, **kwargs):
    """Send notification when new project is registered"""
    if created:
        # Log the creation (in production, send email to coordinator)
        print(f"New project registered: {instance.title}")
        # Example email (uncomment and configure for production):
        # send_mail(
        #     'New Project Registration',
        #     f'A new project "{instance.title}" has been registered by {instance.team_leader}',
        #     settings.DEFAULT_FROM_EMAIL,
        #     ['coordinator@college.edu'],
        #     fail_silently=True,
        # )


@receiver(post_save, sender=Milestone)
def notify_on_milestone_upload(sender, instance, created, **kwargs):
    """Notify guide when milestone is uploaded"""
    if created and instance.file:
        project = instance.project
        if project.guide:
            print(f"Milestone {instance.stage} uploaded for {project.title}")
            # Example notification:
            # send_mail(
            #     'Milestone Uploaded',
            #     f'{project.team_leader} has uploaded {instance.stage} for project "{project.title}"',
            #     settings.DEFAULT_FROM_EMAIL,
            #     [project.guide.email],
            #     fail_silently=True,
            # )


@receiver(post_save, sender=Evaluation)
def notify_coordinator_on_evaluation(sender, instance, created, **kwargs):
    """Notify coordinator when guide submits evaluation"""
    if instance.guide_submitted_at and not created:
        # Check if this is a new guide evaluation
        if instance.guide_rating:
            print(f"Guide evaluation submitted for {instance.project.title}")
            # Notify coordinator to review


@receiver(post_delete, sender=Milestone)
def cleanup_file_on_delete(sender, instance, **kwargs):
    """Clean up file when milestone is deleted"""
    if instance.file:
        try:
            instance.file.delete(save=False)
        except Exception as e:
            print(f"Error deleting file: {e}")