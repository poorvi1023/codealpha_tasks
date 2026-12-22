from django import forms
from django.contrib.auth.models import User

from .models import Project


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ("name", "description")
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class AddMemberForm(forms.Form):
    username = forms.CharField(max_length=150, label="Username of teammate")

    def __init__(self, *args, project, **kwargs):
        super().__init__(*args, **kwargs)
        self.project = project

    def clean_username(self):
        user = User.objects.filter(username__iexact=self.cleaned_data["username"], is_active=True).first()
        if user is None:
            raise forms.ValidationError("No user has that username. Ask them to register first.")
        if self.project.memberships.filter(user=user).exists():
            raise forms.ValidationError("That person is already a member.")
        self.user = user
        return user.username
