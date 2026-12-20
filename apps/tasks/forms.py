from django import forms
from django.db.models import Q

from apps.accounts.models import User
from apps.applications.models import LoanApplication
from apps.branches.models import Branch
from apps.contact.models import ContactEnquiry
from apps.customers.models import Customer
from apps.support.models import SupportTicket

from .models import StaffTask


ASSIGNEE_ROLES = (
    User.Role.APPLICATION_OFFICER,
    User.Role.BRANCH_MANAGER,
    User.Role.CUSTOMER_SUPPORT,
    User.Role.MARKETING_MANAGER,
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
)


class StaffTaskForm(forms.ModelForm):
    due_at = forms.DateTimeField(
        required=False,
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local", "class": "input input-bordered w-full"},
            format="%Y-%m-%dT%H:%M",
        ),
    )

    class Meta:
        model = StaffTask
        fields = (
            "title",
            "description",
            "task_type",
            "customer",
            "application",
            "enquiry",
            "ticket",
            "assigned_to",
            "branch",
            "priority",
            "due_at",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "due_at": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        }

    def __init__(self, *args, user, can_assign=False, **kwargs):
        super().__init__(*args, **kwargs)
        branch = getattr(user, "branch", None) if user.role == User.Role.BRANCH_MANAGER else None
        self.fields["customer"].queryset = Customer.objects.order_by("last_name", "first_name")
        applications = LoanApplication.objects.order_by("-submitted_at")
        enquiries = ContactEnquiry.objects.order_by("-created_at")
        tickets = SupportTicket.objects.order_by("-created_at")
        branches = Branch.objects.filter(is_active=True).order_by("name")
        assignees = User.objects.filter(is_active=True, role__in=ASSIGNEE_ROLES).order_by("first_name", "last_name")
        if branch:
            self.fields["customer"].queryset = self.fields["customer"].queryset.filter(
                Q(preferred_branch=branch) | Q(preferred_branch__isnull=True)
            )
            applications = applications.filter(
                Q(preferred_branch=branch) | Q(assigned_branch=branch)
            )
            enquiries = enquiries.filter(Q(preferred_branch=branch) | Q(preferred_branch__isnull=True))
            tickets = tickets.filter(Q(branch=branch) | Q(branch__isnull=True))
            branches = branches.filter(pk=branch.pk)
            assignees = assignees.filter(Q(branch=branch) | Q(role__in=(User.Role.SUPER_ADMIN, User.Role.SYSTEM_ADMIN)))
        self.fields["application"].queryset = applications
        self.fields["enquiry"].queryset = enquiries
        self.fields["ticket"].queryset = tickets
        self.fields["branch"].queryset = branches
        self.fields["assigned_to"].queryset = assignees
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "input input-bordered w-full")
        self.fields["description"].widget.attrs["class"] = "textarea textarea-bordered w-full"
        if not can_assign:
            self.fields["assigned_to"].queryset = assignees.filter(pk=user.pk)
            self.fields["branch"].disabled = True

    def clean(self):
        cleaned_data = super().clean()
        branch = cleaned_data.get("branch")
        assigned_to = cleaned_data.get("assigned_to")
        application = cleaned_data.get("application")
        enquiry = cleaned_data.get("enquiry")
        ticket = cleaned_data.get("ticket")

        related_branches = {
            related_branch_id
            for related_branch_id in (
                application.preferred_branch_id or application.assigned_branch_id if application else None,
                enquiry.preferred_branch_id if enquiry else None,
                ticket.branch_id if ticket else None,
            )
            if related_branch_id
        }
        if len(related_branches) > 1:
            raise forms.ValidationError("Related records must belong to the same branch.")
        effective_branch_id = branch.pk if branch else next(iter(related_branches), None)
        if branch and related_branches and branch.pk not in related_branches:
            raise forms.ValidationError("The selected task branch does not match the related record.")
        if assigned_to and effective_branch_id and assigned_to.branch_id and assigned_to.branch_id != effective_branch_id:
            if assigned_to.role not in {User.Role.SUPER_ADMIN, User.Role.SYSTEM_ADMIN}:
                self.add_error("assigned_to", "Select an assignee from the task's branch.")
        return cleaned_data
