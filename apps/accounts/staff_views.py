"""
accounts/staff_views.py — Staff user management (create, edit, deactivate).
Only super-admins and system-admins may access these views.
"""

from django import forms as django_forms
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator

from apps.audit.services import log_action
from apps.audit.models import AuditLog
from .models import User


def _require_super(request):
    if not request.user.is_authenticated:
        return redirect("administration:login")
    if request.user.role not in (User.Role.SUPER_ADMIN, User.Role.SYSTEM_ADMIN):
        from django.contrib import messages as _m
        _m.error(request, "Staff management requires System Administrator access.")
        return redirect("administration:dashboard")
    return None


class StaffCreateForm(django_forms.ModelForm):
    password1 = django_forms.CharField(
        label="Password",
        widget=django_forms.PasswordInput(attrs={"class": "input input-bordered input-sm w-full"}),
    )
    password2 = django_forms.CharField(
        label="Confirm Password",
        widget=django_forms.PasswordInput(attrs={"class": "input input-bordered input-sm w-full"}),
    )

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "role", "branch", "is_active"]
        widgets = {
            "first_name": django_forms.TextInput(attrs={"class": "input input-bordered input-sm w-full"}),
            "last_name": django_forms.TextInput(attrs={"class": "input input-bordered input-sm w-full"}),
            "email": django_forms.EmailInput(attrs={"class": "input input-bordered input-sm w-full"}),
            "role": django_forms.Select(attrs={"class": "select select-bordered select-sm w-full"}),
            "branch": django_forms.Select(attrs={"class": "select select-bordered select-sm w-full"}),
        }

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get("password1", "")
        p2 = cleaned.get("password2", "")
        if cleaned.get("role") == User.Role.BRANCH_MANAGER and not cleaned.get("branch"):
            self.add_error("branch", "A branch manager must be assigned to a branch.")
        if p1 and p1 != p2:
            self.add_error("password2", "Passwords do not match.")
        if p1 and len(p1) < 8:
            self.add_error("password1", "Password must be at least 8 characters.")
        return cleaned


class StaffEditForm(django_forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "role", "branch", "is_active", "phone"]
        widgets = {
            "first_name": django_forms.TextInput(attrs={"class": "input input-bordered input-sm w-full"}),
            "last_name": django_forms.TextInput(attrs={"class": "input input-bordered input-sm w-full"}),
            "email": django_forms.EmailInput(attrs={"class": "input input-bordered input-sm w-full"}),
            "role": django_forms.Select(attrs={"class": "select select-bordered select-sm w-full"}),
            "branch": django_forms.Select(attrs={"class": "select select-bordered select-sm w-full"}),
            "phone": django_forms.TextInput(attrs={"class": "input input-bordered input-sm w-full"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["is_active"].widget.attrs["class"] = "checkbox checkbox-sm"
        self.fields["branch"].required = False

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("role") == User.Role.BRANCH_MANAGER and not cleaned.get("branch"):
            self.add_error("branch", "A branch manager must be assigned to a branch.")
        return cleaned


def staff_list(request):
    guard = _require_super(request)
    if guard:
        return guard

    qs = User.objects.select_related("branch").order_by("first_name", "last_name")
    q = request.GET.get("q", "")
    role = request.GET.get("role", "")
    if q:
        from django.db.models import Q
        qs = qs.filter(Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(email__icontains=q))
    if role:
        qs = qs.filter(role=role)

    paginator = Paginator(qs, 25)
    page = paginator.get_page(request.GET.get("page", 1))

    return render(request, "administration/staff/list.html", {
        "page_obj": page,
        "staff": page.object_list,
        "query": q,
        "role_filter": role,
        "role_choices": User.Role.choices,
        "total": paginator.count,
    })


def staff_create(request):
    guard = _require_super(request)
    if guard:
        return guard

    if request.method == "POST":
        form = StaffCreateForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password1"])
            user.save()
            log_action(user=request.user, action=AuditLog.Action.CREATE,
                       description=f"Staff account created: {user.email}", request=request)
            messages.success(request, f"Account created for {user.get_full_name()}.")
            return redirect("administration:staff_edit", pk=user.pk)
    else:
        form = StaffCreateForm()

    return render(request, "administration/staff/form.html", {"form": form, "staff_user": None})


def staff_edit(request, pk):
    guard = _require_super(request)
    if guard:
        return guard

    staff_user = get_object_or_404(User, pk=pk)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "deactivate":
            staff_user.is_active = False
            staff_user.save(update_fields=["is_active"])
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"Staff account deactivated: {staff_user.email}", request=request)
            messages.success(request, f"{staff_user.get_full_name()} has been deactivated.")
            return redirect("administration:staff_list")

        if action == "reactivate":
            staff_user.is_active = True
            staff_user.save(update_fields=["is_active"])
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"Staff account reactivated: {staff_user.email}", request=request)
            messages.success(request, f"{staff_user.get_full_name()} has been reactivated.")
            return redirect("administration:staff_list")

        if action == "reset_password":
            new_pw = request.POST.get("new_password", "").strip()
            if len(new_pw) >= 8:
                staff_user.set_password(new_pw)
                staff_user.save()
                log_action(user=request.user, action=AuditLog.Action.UPDATE,
                           description=f"Password reset by admin for: {staff_user.email}", request=request)
                messages.success(request, "Password updated.")
            else:
                messages.error(request, "Password must be at least 8 characters.")
            return redirect("administration:staff_edit", pk=pk)

        form = StaffEditForm(request.POST, instance=staff_user)
        if form.is_valid():
            form.save()
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"Staff account updated: {staff_user.email}", request=request)
            messages.success(request, "Account updated.")
        return render(request, "administration/staff/form.html", {"form": form, "staff_user": staff_user})

    form = StaffEditForm(instance=staff_user)
    return render(request, "administration/staff/form.html", {"form": form, "staff_user": staff_user})
