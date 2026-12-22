from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from projects.views import get_project

from .forms import CommentForm, TaskForm
from .models import Task


def get_task(user, pk):
    """Return the task, or 404 if the user is not in its project."""
    return get_object_or_404(
        Task.objects.filter(project__memberships__user=user).select_related("project", "assignee", "created_by"),
        pk=pk,
    )


def can_delete(user, task):
    return user.id in (task.project.owner_id, task.created_by_id)


@login_required
def task_create(request, project_pk):
    project = get_project(request.user, project_pk)
    initial = {}
    if request.GET.get("status") in Task.Status.values:
        initial["status"] = request.GET["status"]
    form = TaskForm(request.POST or None, project=project, initial=initial)
    if request.method == "POST" and form.is_valid():
        task = form.save(commit=False)
        task.project = project
        task.created_by = request.user
        task.save()
        messages.success(request, "Task created.")
        return redirect("project_board", pk=project.pk)
    return render(request, "tasks/form.html", {"form": form, "project": project, "title": "New task"})


@login_required
def task_edit(request, pk):
    task = get_task(request.user, pk)
    form = TaskForm(request.POST or None, project=task.project, instance=task)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Task updated.")
        return redirect("task_detail", pk=task.pk)
    return render(request, "tasks/form.html", {"form": form, "project": task.project, "title": "Edit task"})


@login_required
def task_detail(request, pk):
    task = get_task(request.user, pk)
    form = CommentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        comment = form.save(commit=False)
        comment.task = task
        comment.author = request.user
        comment.save()
        messages.success(request, "Comment added.")
        return redirect("task_detail", pk=task.pk)
    return render(request, "tasks/detail.html", {
        "task": task,
        "comments": task.comments.select_related("author"),
        "form": form,
        "statuses": Task.Status.choices,
        "can_delete": can_delete(request.user, task),
    })


@login_required
@require_POST
def task_status(request, pk):
    task = get_task(request.user, pk)
    status = request.POST.get("status")
    if status not in Task.Status.values:
        return HttpResponseBadRequest("Invalid status")
    task.status = status
    task.save(update_fields=["status", "updated_at"])
    if request.headers.get("x-requested-with") == "fetch":  # drag and drop
        return JsonResponse({"ok": True})
    messages.success(request, f"Task moved to {task.get_status_display()}.")
    target = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(target, {request.get_host()}, request.is_secure()):
        return redirect(target)
    return redirect("project_board", pk=task.project_id)


@login_required
def task_delete(request, pk):
    task = get_task(request.user, pk)
    if not can_delete(request.user, task):
        raise PermissionDenied
    if request.method == "POST":
        project_pk = task.project_id
        task.delete()
        messages.success(request, "Task deleted.")
        return redirect("project_board", pk=project_pk)
    return render(request, "confirm_delete.html", {
        "object_name": task.title,
        "warning": "Its comments will be deleted too.",
        "cancel_url": f"/tasks/{task.pk}/",
    })
