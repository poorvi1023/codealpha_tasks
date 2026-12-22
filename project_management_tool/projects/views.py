from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from tasks.models import Task

from .forms import AddMemberForm, ProjectForm
from .models import Project, ProjectMembership


def get_project(user, pk):
    """Return the project, or 404 if the user is not a member."""
    return get_object_or_404(Project.objects.for_user(user), pk=pk)


def get_owned_project(user, pk):
    """Like get_project, but only the owner may continue (403 otherwise)."""
    project = get_project(user, pk)
    if project.owner_id != user.id:
        raise PermissionDenied
    return project


@login_required
def dashboard(request):
    projects = Project.objects.for_user(request.user)
    tasks = Task.objects.filter(project__in=projects)
    total = tasks.count()
    completed = tasks.filter(status=Task.Status.DONE).count()
    upcoming = (
        tasks.exclude(status=Task.Status.DONE)
        .filter(due_date__isnull=False)
        .select_related("project")
        .order_by("due_date", "-priority")[:6]
    )
    return render(request, "dashboard.html", {
        "total_projects": projects.count(),
        "total_tasks": total,
        "completed_tasks": completed,
        "pending_tasks": total - completed,
        "recent_projects": projects.with_progress().prefetch_related("members")[:4],
        "upcoming": upcoming,
    })


@login_required
def project_list(request):
    query = request.GET.get("q", "").strip()
    projects = Project.objects.for_user(request.user).with_progress().prefetch_related("members")
    if query:
        projects = projects.filter(Q(name__icontains=query) | Q(description__icontains=query))
    return render(request, "projects/list.html", {"projects": projects, "query": query})


@login_required
def project_create(request):
    form = ProjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        messages.success(request, "Project created.")
        return redirect("project_board", pk=project.pk)
    return render(request, "projects/form.html", {"form": form, "title": "New project"})


@login_required
def project_edit(request, pk):
    project = get_owned_project(request.user, pk)
    form = ProjectForm(request.POST or None, instance=project)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Project updated.")
        return redirect("project_board", pk=project.pk)
    return render(request, "projects/form.html", {"form": form, "title": "Edit project", "project": project})


@login_required
def project_delete(request, pk):
    project = get_owned_project(request.user, pk)
    if request.method == "POST":
        project.delete()
        messages.success(request, "Project deleted.")
        return redirect("project_list")
    return render(request, "confirm_delete.html", {
        "object_name": project.name,
        "warning": "All its tasks and comments will be deleted too.",
        "cancel_url": f"/projects/{project.pk}/",
    })


@login_required
def project_board(request, pk):
    project = get_object_or_404(Project.objects.for_user(request.user).with_progress(), pk=pk)
    tasks = project.tasks.select_related("assignee").order_by("-priority", F("due_date").asc(nulls_last=True))

    query = request.GET.get("q", "").strip()
    priority = request.GET.get("priority", "")
    assignee = request.GET.get("assignee", "")
    if query:
        tasks = tasks.filter(title__icontains=query)
    if priority.isdecimal():
        tasks = tasks.filter(priority=priority)
    if assignee.isdecimal():
        tasks = tasks.filter(assignee_id=assignee)

    tasks = list(tasks)
    columns = [(value, label, [t for t in tasks if t.status == value]) for value, label in Task.Status.choices]
    return render(request, "projects/board.html", {
        "project": project,
        "columns": columns,
        "members": project.members.all(),
        "statuses": Task.Status.choices,
        "priorities": Task.Priority.choices,
        "query": query,
        "selected_priority": priority,
        "selected_assignee": assignee,
    })


@login_required
def project_members(request, pk):
    project = get_project(request.user, pk)
    is_owner = project.owner_id == request.user.id
    if request.method == "POST" and not is_owner:
        raise PermissionDenied
    form = AddMemberForm(request.POST or None, project=project)
    if request.method == "POST" and form.is_valid():
        ProjectMembership.objects.create(project=project, user=form.user)
        messages.success(request, f"{form.user.username} added to the project.")
        return redirect("project_members", pk=project.pk)
    return render(request, "projects/members.html", {
        "project": project,
        "memberships": project.memberships.select_related("user"),
        "form": form,
        "is_owner": is_owner,
    })


@login_required
@require_POST
def member_remove(request, pk, user_id):
    project = get_owned_project(request.user, pk)
    membership = get_object_or_404(project.memberships, user_id=user_id)
    if membership.user_id == project.owner_id:
        messages.error(request, "The owner cannot be removed.")
    else:
        project.tasks.filter(assignee_id=user_id).update(assignee=None)
        membership.delete()
        messages.success(request, "Member removed. Their tasks are now unassigned.")
    return redirect("project_members", pk=project.pk)
