from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg

from accounts.models import User, CoordinatorProfile
from .models import ProjectTeam, TeamJoinRequest, Milestone, IndividualMarks, Notification
from .forms import ProjectTeamForm, MilestoneUploadForm, IndividualMarksForm

def landing_page(request):
    if request.user.is_authenticated:
        return redirect('projects:dashboard')
    return render(request, 'projects/landing.html')

@login_required
def dashboard_view(request):
    user = request.user
    context = {'role': user.role}
    
    if user.role == User.Role.STUDENT:
        # Student Dashboard Logic
        team = None
        is_leader = False
        try:
            team = user.led_team
            is_leader = True
        except ProjectTeam.DoesNotExist:
            # Check if accepted in any team
            accepted_req = TeamJoinRequest.objects.filter(student=user, status=TeamJoinRequest.Status.ACCEPTED).first()
            if accepted_req:
                team = accepted_req.team
        
        context['team'] = team
        context['is_leader'] = is_leader
        
        if team:
            context['members'] = TeamJoinRequest.objects.filter(team=team, status=TeamJoinRequest.Status.ACCEPTED)
            if is_leader:
                context['pending_requests'] = TeamJoinRequest.objects.filter(team=team, status=TeamJoinRequest.Status.PENDING)
            
            # Milestones & Deadlines
            from .models import GlobalDeadline, ContributionLog
            deadlines_qs = GlobalDeadline.objects.all()
            deadlines = {d.stage: d.deadline_date for d in deadlines_qs}
            context['deadlines'] = deadlines

            stages = [s[0] for s in Milestone.Stage.choices]
            milestones = {}
            approved_count = 0
            for stage in stages:
                m, created = Milestone.objects.get_or_create(team=team, stage=stage)
                milestones[stage] = m
                if m.status == Milestone.Status.APPROVED:
                    approved_count += 1
            context['milestones'] = milestones
            
            # Progress %
            context['progress_percentage'] = int((approved_count / len(stages)) * 100) if stages else 0
            
            # Contribution Logs
            context['contribution_logs'] = ContributionLog.objects.filter(team=team, student=user).order_by('-date')
            
            # Individual Marks
            context['my_marks'] = IndividualMarks.objects.filter(team=team, student=user).first()
            
            # Average Marks for Team
            avg_marks = IndividualMarks.objects.filter(team=team).aggregate(
                avg_internal=Avg('internal_marks'),
                avg_viva=Avg('viva_marks'),
                avg_contrib=Avg('contribution_marks')
            )
            context['team_avg'] = avg_marks
            
            context['is_completed'] = (team.status == ProjectTeam.Status.COMPLETED)
        else:
            context['available_teams'] = ProjectTeam.objects.all()
            context['my_requests'] = TeamJoinRequest.objects.filter(student=user)
            context['team_form'] = ProjectTeamForm()

    elif user.role == User.Role.GUIDE:
        # Guide Dashboard Logic
        teams = ProjectTeam.objects.filter(guide=user)
        context['allotted_teams'] = teams

    elif user.role == User.Role.COORDINATOR:
        # Coordinator Dashboard Logic
        is_approved = user.coordinator_profile.is_approved
        context['is_approved'] = is_approved
        if is_approved:
            context['all_teams'] = ProjectTeam.objects.all()
            context['all_guides'] = User.objects.filter(role=User.Role.GUIDE)
            from .models import GlobalDeadline
            context['global_deadlines'] = GlobalDeadline.objects.all()

    elif user.role == User.Role.ADMIN:
        # Admin Dashboard Logic
        context['all_students'] = User.objects.filter(role=User.Role.STUDENT)
        context['all_guides'] = User.objects.filter(role=User.Role.GUIDE)
        context['all_coordinators'] = CoordinatorProfile.objects.filter(is_approved=True)
        context['pending_coordinators'] = CoordinatorProfile.objects.filter(is_approved=False)
        context['all_teams'] = ProjectTeam.objects.all()
        from .models import GlobalDeadline
        context['global_deadlines'] = GlobalDeadline.objects.all()

    # Notifications
    context['notifications'] = Notification.objects.filter(user=user, is_read=False).order_by('-created_at')

    return render(request, 'projects/dashboard.html', context)

@login_required
def create_team(request):
    if request.method == 'POST' and request.user.role == User.Role.STUDENT:
        form = ProjectTeamForm(request.POST)
        if form.is_valid():
            team = form.save(commit=False)
            team.leader = request.user
            team.save()
            
            # Create an accepted join request for the leader
            TeamJoinRequest.objects.create(
                student=request.user,
                team=team,
                status=TeamJoinRequest.Status.ACCEPTED
            )
            messages.success(request, "Team created successfully!")
    return redirect('projects:dashboard')

@login_required
def request_join_team(request, team_id):
    team = get_object_or_404(ProjectTeam, id=team_id)
    if request.user.role == User.Role.STUDENT:
        req, created = TeamJoinRequest.objects.get_or_create(student=request.user, team=team)
        if not created and req.status != TeamJoinRequest.Status.PENDING:
            req.status = TeamJoinRequest.Status.PENDING
            req.save()
        messages.success(request, f"Requested to join {team.title}")
    return redirect('projects:dashboard')

@login_required
def handle_join_request(request, req_id, action):
    req = get_object_or_404(TeamJoinRequest, id=req_id)
    is_leader = False
    try:
        if request.user.led_team == req.team:
            is_leader = True
    except ProjectTeam.DoesNotExist:
        pass

    if is_leader:
        if action == 'accept':
            req.status = TeamJoinRequest.Status.ACCEPTED
            req.save()
            messages.success(request, f"{req.student.get_full_name() or req.student.username} has been added to the team.")
        elif action == 'reject':
            req.status = TeamJoinRequest.Status.REJECTED
            req.save()
            messages.error(request, "Request rejected.")
    return redirect('projects:dashboard')

@login_required
def admin_handle_coordinator(request, coord_id, action):
    if request.user.role == User.Role.ADMIN:
        coord = get_object_or_404(CoordinatorProfile, id=coord_id)
        if action == 'approve':
            coord.is_approved = True
            coord.save()
            messages.success(request, f"Coordinator {coord.user.get_full_name() or coord.user.username} approved.")
        elif action == 'reject':
            coord.user.delete()
            messages.error(request, "Coordinator request rejected and account removed.")
    return redirect('projects:dashboard')

@login_required
def allocate_guide(request, team_id):
    if request.user.role == User.Role.COORDINATOR and request.user.coordinator_profile.is_approved:
        if request.method == 'POST':
            team = get_object_or_404(ProjectTeam, id=team_id)
            guide_id = request.POST.get('guide_id')
            if guide_id:
                guide = get_object_or_404(User, id=guide_id, role=User.Role.GUIDE)
                team.guide = guide
                team.status = ProjectTeam.Status.IN_PROGRESS
                team.save()
                messages.success(request, f"Guide {guide.get_full_name() or guide.username} allocated to team {team.title}.")
    return redirect('projects:dashboard')

@login_required
def upload_milestone(request, stage):
    team = None
    if hasattr(request.user, 'led_team'):
        team = request.user.led_team
    else:
        req = TeamJoinRequest.objects.filter(student=request.user, status=TeamJoinRequest.Status.ACCEPTED).first()
        if req:
            team = req.team

    if team and request.method == 'POST':
        milestone = get_object_or_404(Milestone, team=team, stage=stage)
        form = MilestoneUploadForm(request.POST, request.FILES, instance=milestone)
        if form.is_valid():
            m = form.save(commit=False)
            m.status = Milestone.Status.SUBMITTED
            from django.utils import timezone
            m.submitted_at = timezone.now()
            m.save()
            messages.success(request, f"{stage} uploaded successfully!")
    return redirect('projects:dashboard')

@login_required
def guide_team_detail(request, team_id):
    team = get_object_or_404(ProjectTeam, id=team_id, guide=request.user)
    
    students = [team.leader]
    for req in TeamJoinRequest.objects.filter(team=team, status=TeamJoinRequest.Status.ACCEPTED):
        if req.student != team.leader:
            students.append(req.student)
            
    milestones = Milestone.objects.filter(team=team)
    
    avg_marks = IndividualMarks.objects.filter(team=team).aggregate(
        avg_internal=Avg('internal_marks'),
        avg_viva=Avg('viva_marks'),
        avg_contrib=Avg('contribution_marks')
    )
    
    context = {
        'team': team,
        'students': students,
        'milestones': milestones,
        'team_avg': avg_marks,
        'marks_forms': {s.id: IndividualMarksForm(instance=IndividualMarks.objects.filter(team=team, student=s).first()) for s in students}
    }
    return render(request, 'projects/guide_team_detail.html', context)

@login_required
def submit_marks(request, team_id, student_id):
    team = get_object_or_404(ProjectTeam, id=team_id, guide=request.user)
    student = get_object_or_404(User, id=student_id)
    
    if request.method == 'POST':
        marks_instance, created = IndividualMarks.objects.get_or_create(team=team, student=student)
        form = IndividualMarksForm(request.POST, instance=marks_instance)
        if form.is_valid():
            m = form.save(commit=False)
            m.status = IndividualMarks.Status.SUBMITTED_TO_COORDINATOR
            m.save()
            messages.success(request, f"Marks submitted for {student.username}.")
            
    return redirect('projects:guide_team_detail', team_id=team.id)

@login_required
def add_contribution(request):
    if request.method == 'POST' and request.user.role == User.Role.STUDENT:
        team = getattr(request.user, 'led_team', None)
        if not team:
            req = TeamJoinRequest.objects.filter(student=request.user, status=TeamJoinRequest.Status.ACCEPTED).first()
            if req:
                team = req.team
        
        if team:
            date_str = request.POST.get('date')
            hours = request.POST.get('hours')
            desc = request.POST.get('description')
            if date_str and hours and desc:
                from .models import ContributionLog
                ContributionLog.objects.create(
                    student=request.user,
                    team=team,
                    date=date_str,
                    hours=hours,
                    description=desc
                )
                messages.success(request, "Contribution logged successfully!")
    return redirect('projects:dashboard')

@login_required
def set_deadline(request):
    if request.method == 'POST' and request.user.role == User.Role.COORDINATOR and request.user.coordinator_profile.is_approved:
        stage = request.POST.get('stage')
        deadline_str = request.POST.get('deadline')
        if stage and deadline_str:
            from .models import GlobalDeadline
            deadline, created = GlobalDeadline.objects.get_or_create(stage=stage, defaults={'deadline_date': deadline_str})
            if not created:
                deadline.deadline_date = deadline_str
                deadline.save()
            messages.success(request, f"Deadline set for {stage}.")
    return redirect('projects:dashboard')

@login_required
def download_certificate(request, team_id):
    team = get_object_or_404(ProjectTeam, id=team_id)
    if team.status == ProjectTeam.Status.COMPLETED:
        return render(request, 'projects/certificate.html', {'team': team})
    messages.error(request, "Project is not completed yet.")
    return redirect('projects:dashboard')

@login_required
def upload_milestone_dynamic(request):
    team = getattr(request.user, 'led_team', None)
    if not team:
        req = TeamJoinRequest.objects.filter(student=request.user, status=TeamJoinRequest.Status.ACCEPTED).first()
        if req:
            team = req.team

    if team and request.method == 'POST':
        stage = request.POST.get('stage')
        if stage:
            milestone, created = Milestone.objects.get_or_create(team=team, stage=stage)
            form = MilestoneUploadForm(request.POST, request.FILES, instance=milestone)
            if form.is_valid():
                m = form.save(commit=False)
                m.status = Milestone.Status.SUBMITTED
                from django.utils import timezone
                m.submitted_at = timezone.now()
                m.save()
                messages.success(request, f"{milestone.get_stage_display()} uploaded successfully!")
    return redirect('projects:dashboard')
