from django import forms
from django.core.exceptions import ValidationError
from .models import Project, Milestone, Guide, Evaluation, DOMAIN_CHOICES, MILESTONE_STAGES


class ProjectRegistrationForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = [
            "title", "description", "domain",
            "team_leader", "team_member_2",
            "team_member_3", "team_member_4",
            "team_leader_email", "team_leader_phone",
            "github_link", "demo_link"
        ]

    def clean_title(self):
        title = self.cleaned_data["title"]
        if Project.objects.filter(title__iexact=title).exists():
            raise ValidationError("Project title already exists.")
        return title


class ProjectUpdateForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = "__all__"


class GuideAllotmentForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["guide"]


class MilestoneUploadForm(forms.ModelForm):
    class Meta:
        model = Milestone
        fields = ["stage", "file", "remarks"]


class GuideEvaluationForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = [
            "guide_rating",
            "innovation_marks",
            "presentation_marks",
            "implementation_marks",
            "comments",
        ]


class CoordinatorApprovalForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = [
            "coordinator_approval",
            "comments",
        ]


class PublicationStatusForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = [
            "publication_status",
        ]


class ProjectFilterForm(forms.Form):
    guide = forms.ModelChoiceField(
        queryset=Guide.objects.all(),
        required=False
    )

    domain = forms.ChoiceField(
        choices=[("", "All Domains")] + list(DOMAIN_CHOICES),
        required=False
    )

    publication_status = forms.ChoiceField(
        choices=[
            ("", "All"),
            ("PENDING", "Pending"),
            ("APPROVED", "Approved"),
            ("REJECTED", "Rejected"),
        ],
        required=False
    )