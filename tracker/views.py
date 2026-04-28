from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
import csv

from .models import Project, Guide, Milestone, Evaluation
from .forms import (
    ProjectRegistrationForm,
    GuideAllotmentForm,
    MilestoneUploadForm,
    GuideEvaluationForm,
    CoordinatorApprovalForm,
    PublicationStatusForm,
)


# ================= Student Views =================

def project_list(request):
    projects = Project.objects.all().order_by("-created_at")
    return render(request, "tracker/project_list.html", {"projects": projects})


def project_register(request):
    if request.method == "POST":
        form = ProjectRegistrationForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)

            if request.user.is_authenticated:
                project.created_by = request.user

            project.save()

            messages.success(request, "Project registered successfully.")
            return redirect("tracker:project_detail", pk=project.pk)
    else:
        form = ProjectRegistrationForm()

    return render(
        request,
        "tracker/project_register.html",
        {"form": form}
    )


def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    milestones = project.milestones.all()

    return render(
        request,
        "tracker/project_detail.html",
        {
            "project": project,
            "milestones": milestones,
        }
    )


@login_required
def milestone_upload(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)

    if request.method == "POST":
        form = MilestoneUploadForm(request.POST, request.FILES)

        if form.is_valid():
            milestone = form.save(commit=False)
            milestone.project = project

            last = Milestone.objects.filter(
                project=project,
                stage=milestone.stage
            ).order_by("-version").first()

            milestone.version = 1 if not last else last.version + 1
            milestone.save()

            messages.success(request, "Milestone uploaded.")
            return redirect("tracker:project_detail", pk=project.pk)
    else:
        form = MilestoneUploadForm()

    return render(
        request,
        "tracker/upload.html",
        {"form": form, "project": project}
    )


# ================= Admin Views =================

@login_required
def admin_dashboard(request):
    total = Project.objects.count()
    guides = Guide.objects.count()
    completed = Project.objects.filter(status="COMPLETED").count()

    return render(
        request,
        "tracker/admin_dashboard.html",
        {
            "total": total,
            "guides": guides,
            "completed": completed,
        }
    )


@login_required
def allot_guide(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)

    if request.method == "POST":
        form = GuideAllotmentForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, "Guide allotted successfully.")
            return redirect("tracker:admin_dashboard")
    else:
        form = GuideAllotmentForm(instance=project)

    return render(
        request,
        "tracker/allot_guide.html",
        {"form": form, "project": project}
    )


@login_required
def guide_list(request):
    guides = Guide.objects.all()
    return render(request, "tracker/guide_list.html", {"guides": guides})


@login_required
def guide_create(request):
    return HttpResponse("Guide Create Page")


# ================= Guide Views =================

@login_required
def guide_evaluation(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)

    evaluation, created = Evaluation.objects.get_or_create(project=project)

    if request.method == "POST":
        form = GuideEvaluationForm(request.POST, instance=evaluation)
        if form.is_valid():
            obj = form.save(commit=False)
            if project.guide:
                obj.guide = project.guide
            obj.save()
            messages.success(request, "Evaluation submitted.")
            return redirect("tracker:project_detail", pk=project.pk)
    else:
        form = GuideEvaluationForm(instance=evaluation)

    return render(
        request,
        "tracker/evaluate.html",
        {"form": form, "project": project}
    )


# ================= Coordinator Views =================

@login_required
def coordinator_dashboard(request):
    evaluations = Evaluation.objects.all()
    return render(
        request,
        "tracker/coordinator_dashboard.html",
        {"evaluations": evaluations}
    )


@login_required
def coordinator_approve(request, evaluation_pk):
    evaluation = get_object_or_404(Evaluation, pk=evaluation_pk)

    if request.method == "POST":
        form = CoordinatorApprovalForm(request.POST, instance=evaluation)
        if form.is_valid():
            form.save()
            messages.success(request, "Approved successfully.")
            return redirect("tracker:coordinator_dashboard")
    else:
        form = CoordinatorApprovalForm(instance=evaluation)

    return render(
        request,
        "tracker/approve.html",
        {"form": form}
    )


@login_required
def publication_update(request, evaluation_pk):
    evaluation = get_object_or_404(Evaluation, pk=evaluation_pk)

    if request.method == "POST":
        form = PublicationStatusForm(request.POST, instance=evaluation)
        if form.is_valid():
            form.save()
            messages.success(request, "Publication updated.")
            return redirect("tracker:coordinator_dashboard")
    else:
        form = PublicationStatusForm(instance=evaluation)

    return render(
        request,
        "tracker/publication.html",
        {"form": form}
    )


# ================= CSV Export =================

@login_required
def export_projects_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = "attachment; filename=projects.csv"

    writer = csv.writer(response)
    writer.writerow(["Title", "Domain", "Guide", "Status"])

    for p in Project.objects.all():
        guide_name = p.guide.user.username if p.guide else "Not Assigned"
        writer.writerow([p.title, p.domain, guide_name, p.status])

    return response


# ================= AJAX =================

def check_title_ajax(request):
    title = request.GET.get("title", "")
    exists = Project.objects.filter(title__iexact=title).exists()
    return JsonResponse({"exists": exists})


def get_seat_count_ajax(request):
    count = Guide.objects.count()
    return JsonResponse({"available": count})


# ================= Errors =================

def handler403(request, exception):
    return HttpResponse("403 Forbidden")


def handler404(request, exception):
    return HttpResponse("404 Not Found")


def handler500(request):
    return HttpResponse("500 Server Error")