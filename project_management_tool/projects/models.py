from django.conf import settings
from django.db import models
from django.db.models import Count, Q


class ProjectQuerySet(models.QuerySet):
    def for_user(self, user):
        """Only projects this user belongs to. Used everywhere for security."""
        return self.filter(memberships__user=user)

    def with_progress(self):
        return self.annotate(
            task_total=Count("tasks"),
            task_done=Count("tasks", filter=Q(tasks__status="done")),
        ).order_by("-updated_at")


class Project(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, max_length=2000)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_projects")
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, through="ProjectMembership", related_name="projects")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ProjectQuerySet.as_manager()

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # The creator is always a member of their own project.
        ProjectMembership.objects.get_or_create(project=self, user=self.owner)

    @property
    def progress(self):
        """Percentage of completed tasks (needs with_progress())."""
        total = getattr(self, "task_total", 0)
        return round(self.task_done * 100 / total) if total else 0


class ProjectMembership(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships")
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["joined_at"]
        constraints = [models.UniqueConstraint(fields=["project", "user"], name="unique_project_member")]

    def __str__(self):
        return f"{self.user} in {self.project}"
