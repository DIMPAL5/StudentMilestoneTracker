from django import forms
from .models import ProjectTeam, Milestone, IndividualMarks

class ProjectTeamForm(forms.ModelForm):
    class Meta:
        model = ProjectTeam
        fields = ['title', 'description']

class MilestoneUploadForm(forms.ModelForm):
    class Meta:
        model = Milestone
        fields = ['file']

class IndividualMarksForm(forms.ModelForm):
    class Meta:
        model = IndividualMarks
        fields = ['internal_marks', 'viva_marks', 'contribution_marks', 'guide_remarks', 'improvement_suggestions']
