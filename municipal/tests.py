from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import District, Role, StaffProfile, Status, WorkRequest, WorkType


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class AccessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.head = users.create_user("head", password="test-pass")
        cls.worker = users.create_user("worker", password="test-pass")
        cls.reviewer = users.create_user("reviewer", password="test-pass")
        cls.unassigned = users.create_user("unassigned", password="test-pass")
        StaffProfile.objects.create(user=cls.head, role=Role.HEAD, work_type=WorkType.ROADS)
        StaffProfile.objects.create(
            user=cls.worker, role=Role.WORKER, work_type=WorkType.ROADS, district=District.NORTH
        )
        StaffProfile.objects.create(
            user=cls.reviewer, role=Role.REVIEWER, district=District.NORTH
        )
        cases = [
            ("new", WorkType.ROADS, District.NORTH, Status.CREATED),
            ("in_progress", WorkType.ROADS, District.NORTH, Status.IN_PROGRESS),
            ("done", WorkType.ROADS, District.NORTH, Status.DONE),
            ("confirmed", WorkType.ROADS, District.NORTH, Status.CONFIRMED),
            ("wrong_district", WorkType.ROADS, District.CENTRAL, Status.DONE),
            ("other_type", WorkType.PARKS, District.NORTH, Status.DONE),
        ]
        for title, work_type, district, status in cases:
            item = WorkRequest.objects.create(
                title=title, work_type=work_type, district=district, status=status
            )
            setattr(cls, title, item)

    def test_head_sees_own_work_type_across_districts_and_cannot_change(self):
        self.client.force_login(self.head)
        self.assert_visible("new", "in_progress", "done", "confirmed", "wrong_district")
        self.assertNotContains(self.client.get(reverse("board")), 'name="target"')
        self.assertEqual(self.move(self.new, Status.IN_PROGRESS).status_code, 403)

    def test_worker_sees_own_type_and_district_and_can_advance(self):
        self.client.force_login(self.worker)
        self.assert_visible("new", "in_progress", "done", "confirmed")
        board = self.client.get(reverse("board"))
        self.assertContains(board, 'name="target"', count=2)
        self.assertContains(board, "Взять в работу", count=1)
        self.assertContains(board, "Отметить выполненной", count=1)
        self.assertEqual(self.move(self.new, Status.DONE).status_code, 403)
        self.assertEqual(self.move(self.new, Status.IN_PROGRESS).status_code, 302)
        self.assertEqual(self.move(self.new, Status.IN_PROGRESS).status_code, 403)
        self.assertEqual(self.move(self.new, Status.DONE).status_code, 302)
        self.assertEqual(self.move(self.done, Status.CONFIRMED).status_code, 403)
        self.assertEqual(self.move(self.other_type, Status.IN_PROGRESS).status_code, 404)
        self.assertEqual(self.move(self.wrong_district, Status.CONFIRMED).status_code, 404)
        self.new.refresh_from_db()
        self.assertEqual(self.new.status, Status.DONE)

    def test_reviewer_sees_only_completed_work_in_own_district(self):
        self.client.force_login(self.reviewer)
        self.assert_visible("done", "other_type")
        self.assertContains(self.client.get(reverse("board")), "Подтвердить", count=2)
        self.assertEqual(self.move(self.new, Status.CONFIRMED).status_code, 404)
        self.assertEqual(self.move(self.wrong_district, Status.CONFIRMED).status_code, 404)
        self.assertEqual(self.move(self.done, Status.IN_PROGRESS).status_code, 403)
        self.assertEqual(self.move(self.other_type, Status.CONFIRMED).status_code, 302)
        self.assert_visible("done")
        self.other_type.refresh_from_db()
        self.assertEqual(self.other_type.status, Status.CONFIRMED)

    def test_anonymous_and_unassigned_users_have_no_access(self):
        self.assertRedirects(self.client.get(reverse("board")), reverse("login") + "?next=/")
        self.client.force_login(self.unassigned)
        self.assertEqual(self.client.get(reverse("board")).status_code, 403)

    def test_valid_session_requires_csrf_and_post_for_mutations(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.worker)
        url = reverse("change_status", args=[self.new.pk])
        self.assertEqual(client.get(url).status_code, 405)
        self.assertEqual(client.post(url, {"target": Status.IN_PROGRESS}).status_code, 403)
        client.get(reverse("board"))
        token = client.cookies["abac_csrftoken"].value
        response = client.post(url, {"target": Status.IN_PROGRESS, "csrfmiddlewaretoken": token})
        self.assertEqual(response.status_code, 302)

    def assert_visible(self, *expected):
        response = self.client.get(reverse("board"))
        self.assertEqual(response.status_code, 200)
        actual = {request.title for request, _ in response.context["rows"]}
        self.assertEqual(actual, set(expected))

    def move(self, request, status):
        return self.client.post(reverse("change_status", args=[request.pk]), {"target": status})
