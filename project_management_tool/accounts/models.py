from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Extra details about a user (Django's User already stores login data)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    job_title = models.CharField(max_length=100, blank=True)
    bio = models.TextField(max_length=500, blank=True)

    def __str__(self):
        return f"Profile of {self.user}"
