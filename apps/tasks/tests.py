from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

from apps.accounts.models import User
from apps.applications.models import LoanApplication
from apps.audit.models import AuditLog
from apps.branches.models import Branch

from .models import StaffTask
from .services import create_application_review_task, create_task


class StaffTaskWorkflowTests(TestCase):
    def setUp(self):
        self.officer = User.objects.create_user(
            email="task-officer@example.com",
            password="StrongPassword1!",
            first_name="Task",
            last_name="Officer",
            role=User.Role.APPLICATION_OFFICER,
        )
        self.other_officer = User.objects.create_user(
            email="other-officer@example.com",
            password="StrongPassword1!",
            first_name="Other",
            last_name="Officer",
            role=User.Role.APPLICATION_OFFICER,
        )
        self.application = LoanApplication.objects.create(
            reference="KC-APP-2026-910001",
            first_name="Jane",
            last_name="Customer",
            phone="0700000000",
        )

    def test_application_review_task_creation_is_idempotent(self):
        first = create_application_review_task(self.application)
        second = create_application_review_task(self.application)

        self.assertEqual(first.pk, second.pk)
        self.assertEqual(StaffTask.objects.count(), 1)
        self.assertEqual(first.application, self.application)
        self.assertEqual(first.task_type, StaffTask.Type.REVIEW_APPLICATION)

    def test_assigned_officer_can_complete_task_and_write_outcome(self):
        task = create_task(
            title="Call customer",
            task_type=StaffTask.Type.CALL_CUSTOMER,
            assigned_to=self.officer,
            created_by=self.officer,
            due_at=timezone.now() - timedelta(hours=1),
        )
        self.client.force_login(self.officer)

        detail_url = reverse("administration:tasks:detail", kwargs={"pk": task.pk})
        response = self.client.post(
            detail_url,
            {
                "action": "status",
                "status": StaffTask.Status.COMPLETED,
                "outcome": "Customer reached; documents expected Friday.",
            },
        )

        self.assertRedirects(response, detail_url)
        task.refresh_from_db()
        self.assertEqual(task.status, StaffTask.Status.COMPLETED)
        self.assertIsNotNone(task.completed_at)
        self.assertIn("documents expected", task.outcome)
        self.assertGreaterEqual(
            AuditLog.objects.filter(object_id=task.pk).count(),
            1,
        )

    def test_staff_cannot_view_another_officers_task(self):
        task = create_task(
            title="Private assignment",
            task_type=StaffTask.Type.GENERAL,
            assigned_to=self.other_officer,
            created_by=self.other_officer,
        )
        self.client.force_login(self.officer)

        response = self.client.get(
            reverse("administration:tasks:detail", kwargs={"pk": task.pk})
        )

        self.assertEqual(response.status_code, 404)

    def test_branch_manager_cannot_assign_task_outside_their_branch(self):
        branch = Branch.objects.create(
            name="Kitale",
            code="KIT",
            county="Trans Nzoia",
            town="Kitale",
            physical_address="Main Street",
        )
        other_branch = Branch.objects.create(
            name="Eldoret",
            code="ELD",
            county="Uasin Gishu",
            town="Eldoret",
            physical_address="Market Street",
        )
        manager = User.objects.create_user(
            email="manager@example.com",
            password="StrongPassword1!",
            first_name="Branch",
            last_name="Manager",
            role=User.Role.BRANCH_MANAGER,
            branch=branch,
        )
        out_of_branch = User.objects.create_user(
            email="remote@example.com",
            password="StrongPassword1!",
            first_name="Remote",
            last_name="Officer",
            role=User.Role.APPLICATION_OFFICER,
            branch=other_branch,
        )
        task = StaffTask.objects.create(
            reference="KC-TASK-2026-900001",
            title="Branch task",
            branch=branch,
            created_by=manager,
        )
        self.client.force_login(manager)

        response = self.client.post(
            reverse("administration:tasks:detail", kwargs={"pk": task.pk}),
            {
                "action": "save",
                "title": task.title,
                "task_type": StaffTask.Type.GENERAL,
                "assigned_to": out_of_branch.pk,
                "branch": branch.pk,
                "priority": StaffTask.Priority.MEDIUM,
            },
        )

        self.assertEqual(response.status_code, 200)
        task.refresh_from_db()
        self.assertIsNone(task.assigned_to)

    def test_editing_enquiry_task_does_not_require_a_customer_record(self):
        from apps.contact.models import ContactEnquiry

        manager = User.objects.create_user(
            email="task-manager@example.com",
            password="StrongPassword1!",
            first_name="Task",
            last_name="Manager",
            role=User.Role.SYSTEM_ADMIN,
        )
        enquiry = ContactEnquiry.objects.create(
            reference="KC-ENQ-2026-910001",
            full_name="Jane Customer",
            phone="0700000000",
            subject="Loan enquiry",
            message="Please call me.",
        )
        task = create_task(
            title="Respond to enquiry",
            task_type=StaffTask.Type.RESPOND_ENQUIRY,
            enquiry=enquiry,
            created_by=manager,
        )
        self.client.force_login(manager)

        response = self.client.post(
            reverse("administration:tasks:detail", kwargs={"pk": task.pk}),
            {
                "action": "save",
                "title": task.title,
                "task_type": task.task_type,
                "enquiry": enquiry.pk,
                "priority": task.priority,
            },
        )

        self.assertRedirects(
            response,
            reverse("administration:tasks:detail", kwargs={"pk": task.pk}),
        )
        task.refresh_from_db()
        self.assertEqual(task.enquiry, enquiry)
        self.assertIsNone(task.customer)

    def test_branch_manager_without_branch_cannot_view_tasks(self):
        manager = User.objects.create_user(
            email="unassigned-manager@example.com",
            password="StrongPassword1!",
            first_name="Unassigned",
            last_name="Manager",
            role=User.Role.BRANCH_MANAGER,
        )
        task = create_task(
            title="Unscoped task",
            task_type=StaffTask.Type.GENERAL,
            created_by=manager,
        )
        self.client.force_login(manager)

        response = self.client.get(
            reverse("administration:tasks:detail", kwargs={"pk": task.pk})
        )

        self.assertEqual(response.status_code, 404)
