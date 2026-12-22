from django import forms
from django.utils import timezone

from .models import Comment, Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ("title", "description", "assignee", "status", "priority", "due_date")
        labels = {"assignee": "Assigned to", "due_date": "Deadline"}
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "due_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def __init__(self, *args, project, **kwargs):
        super().__init__(*args, **kwargs)
        # Tasks can only be assigned to members of this project.
        self.fields["assignee"].queryset = project.members.order_by("username")
        self.fields["assignee"].empty_label = "Unassigned"

    def clean_due_date(self):
        due = self.cleaned_data.get("due_date")
        if due and "due_date" in self.changed_data and due < timezone.localdate():
            raise forms.ValidationError("The deadline cannot be in the past.")
        return due


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("body",)
        labels = {"body": "Add a comment"}
        widgets = {"body": forms.Textarea(attrs={"rows": 3, "placeholder": "Write a message to your team..."})}
