from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import Comment, Task

from .models import Project

PASSWORD = "Str0ng-test-pass!"  # only used inside the temporary test database


class BaseTest(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner", password=PASSWORD)
        self.member = User.objects.create_user("member", password=PASSWORD)
        self.outsider = User.objects.create_user("outsider", password=PASSWORD)
        self.project = Project.objects.create(name="Demo", owner=self.owner)
        self.project.members.add(self.member)
        self.task = Task.objects.create(project=self.project, title="First task", created_by=self.owner)


class AuthTests(BaseTest):
    def test_register_login_logout(self):
        response = self.client.post(reverse("register"), {
            "username": "newbie", "email": "newbie@example.com",
            "password1": PASSWORD, "password2": PASSWORD,
        })
        self.assertRedirects(response, reverse("dashboard"))
        user = User.objects.get(username="newbie")
        self.assertNotEqual(user.password, PASSWORD)  # hashed
        self.client.post(reverse("logout"))
        self.assertNotIn("_auth_user_id", self.client.session)
        response = self.client.post(reverse("login"), {"username": "newbie", "password": PASSWORD})
        self.assertRedirects(response, reverse("dashboard"))

    def test_login_required(self):
        for url in ["/", "/projects/", "/profile/", f"/projects/{self.project.pk}/", f"/tasks/{self.task.pk}/"]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302, url)
            self.assertIn("/login/", response.url)

    def test_profile_update(self):
        self.client.force_login(self.owner)
        self.client.post(reverse("profile"), {"first_name": "Asha", "job_title": "Student"})
        self.owner.refresh_from_db()
        self.assertEqual(self.owner.first_name, "Asha")
        self.assertEqual(self.owner.profile.job_title, "Student")


class PageTests(BaseTest):
    def test_every_page_loads(self):
        self.client.force_login(self.owner)
        p, t = self.project.pk, self.task.pk
        urls = ["/", "/projects/", "/projects/new/", "/profile/", f"/projects/{p}/",
                f"/projects/{p}/?q=First&priority=2&assignee={self.owner.pk}",
                f"/projects/{p}/edit/", f"/projects/{p}/delete/", f"/projects/{p}/members/",
                f"/projects/{p}/tasks/new/", f"/tasks/{t}/", f"/tasks/{t}/edit/", f"/tasks/{t}/delete/"]
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 200, url)


class ProjectTests(BaseTest):
    def test_create_edit_delete(self):
        self.client.force_login(self.owner)
        self.client.post(reverse("project_create"), {"name": "Website"})
        project = Project.objects.get(name="Website")
        self.assertIn(self.owner, project.members.all())
        self.client.post(reverse("project_edit", args=[project.pk]), {"name": "Website 2"})
        project.refresh_from_db()
        self.assertEqual(project.name, "Website 2")
        self.client.post(reverse("project_delete", args=[project.pk]))
        self.assertFalse(Project.objects.filter(pk=project.pk).exists())

    def test_outsider_gets_404(self):
        self.client.force_login(self.outsider)
        for name in ["project_board", "project_edit", "project_delete", "project_members"]:
            response = self.client.post(reverse(name, args=[self.project.pk]))
            self.assertEqual(response.status_code, 404, name)

    def test_member_cannot_manage_project(self):
        self.client.force_login(self.member)
        for name in ["project_edit", "project_delete", "project_members"]:
            response = self.client.post(reverse(name, args=[self.project.pk]))
            self.assertEqual(response.status_code, 403, name)

    def test_add_and_remove_member(self):
        self.client.force_login(self.owner)
        self.client.post(reverse("project_members", args=[self.project.pk]), {"username": "outsider"})
        self.assertIn(self.outsider, self.project.members.all())
        self.task.assignee = self.outsider
        self.task.save()
        self.client.post(reverse("member_remove", args=[self.project.pk, self.outsider.pk]))
        self.task.refresh_from_db()
        self.assertNotIn(self.outsider, self.project.members.all())
        self.assertIsNone(self.task.assignee)


class TaskTests(BaseTest):
    def data(self, **changes):
        base = {"title": "Design", "status": "todo", "priority": 3, "assignee": self.member.pk,
                "due_date": timezone.localdate() + timedelta(days=2)}
        return {**base, **changes}

    def test_create_assign_edit_delete(self):
        self.client.force_login(self.owner)
        self.client.post(reverse("task_create", args=[self.project.pk]), self.data())
        task = Task.objects.get(title="Design")
        self.assertEqual(task.assignee, self.member)
        self.client.post(reverse("task_edit", args=[task.pk]), self.data(title="Design v2"))
        task.refresh_from_db()
        self.assertEqual(task.title, "Design v2")
        self.client.post(reverse("task_delete", args=[task.pk]))
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())

    def test_cannot_assign_outsider_or_past_date(self):
        self.client.force_login(self.owner)
        url = reverse("task_create", args=[self.project.pk])
        self.client.post(url, self.data(assignee=self.outsider.pk))
        self.client.post(url, self.data(due_date=timezone.localdate() - timedelta(days=1)))
        self.assertFalse(Task.objects.filter(title="Design").exists())

    def test_status_update(self):
        self.client.force_login(self.member)
        url = reverse("task_status", args=[self.task.pk])
        self.client.post(url, {"status": "done"})
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, "done")
        self.assertEqual(self.client.post(url, {"status": "wrong"}).status_code, 400)
        self.assertEqual(self.client.get(url).status_code, 405)

    def test_member_cannot_delete_others_task(self):
        self.client.force_login(self.member)
        response = self.client.post(reverse("task_delete", args=[self.task.pk]))
        self.assertEqual(response.status_code, 403)

    def test_outsider_cannot_touch_task(self):
        self.client.force_login(self.outsider)
        for name in ["task_detail", "task_edit", "task_status", "task_delete"]:
            response = self.client.post(reverse(name, args=[self.task.pk]), {"status": "done", "body": "hi"})
            self.assertEqual(response.status_code, 404, name)
        self.assertEqual(Comment.objects.count(), 0)

    def test_comments(self):
        self.client.force_login(self.member)
        url = reverse("task_detail", args=[self.task.pk])
        self.client.post(url, {"body": "Looks good"})
        response = self.client.get(url)
        self.assertContains(response, "Looks good")
        self.assertEqual(Comment.objects.get().author, self.member)

    def test_csrf_is_enforced(self):
        client = self.client_class(enforce_csrf_checks=True)
        client.force_login(self.owner)
        response = client.post(reverse("task_status", args=[self.task.pk]), {"status": "done"})
        self.assertEqual(response.status_code, 403)


class DashboardTests(BaseTest):
    def test_statistics(self):
        Task.objects.create(project=self.project, title="Finished", status="done")
        other = Project.objects.create(name="Private", owner=self.outsider)
        Task.objects.create(project=other, title="Hidden")
        self.client.force_login(self.member)
        context = self.client.get(reverse("dashboard")).context
        self.assertEqual(
            [context[k] for k in ("total_projects", "total_tasks", "completed_tasks", "pending_tasks")],
            [1, 2, 1, 1],
        )
        self.assertEqual(context["recent_projects"][0].progress, 50)
