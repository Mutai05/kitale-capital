"""
accounts/admin_views.py

Administration dashboard views — Applications, Customers, Products,
Branches listing, Support tickets, Contact enquiries, Documents.

Every view enforces authentication plus role rules from
accounts.permissions, consults workflow tables before mutating status,
and writes audit entries for sensitive operations.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Count, Q
from django.core.paginator import Paginator
from django.core.files.storage import FileSystemStorage
from django.http import FileResponse, Http404, HttpResponseForbidden
from django.utils import timezone
from django.conf import settings
from django.utils.encoding import smart_str
import mimetypes
import os

from apps.accounts.permissions import (
    can_edit_products, can_review_products, can_publish_products,
    can_decide_applications, can_assign_applications, can_manage_tickets,
    apply_branch_scope, branch_scope,
)
from apps.applications.models import LoanApplication, ApplicationActivity, FollowUp, ApplicationDocument
from apps.applications.forms import DocumentUploadForm, FollowUpForm
from apps.applications.workflow import ALLOWED_TRANSITIONS, can_transition, DECISION_STATUSES
from apps.customers.models import Customer, CustomerNote
from apps.products.models import Product, ProductCategory, ProductFee, ProductRequirement
from apps.products.forms import CategoryForm, ProductForm, ProductFeeForm, ProductRequirementForm
from apps.products.workflow import can_transition as product_can_transition
from apps.branches.models import Branch
from apps.support.models import SupportTicket, SupportMessage
from apps.support.forms import TicketReplyForm, InternalNoteForm
from apps.contact.models import ContactEnquiry
from apps.audit.models import AuditLog
from apps.audit.services import log_action
from apps.notifications.services import send_email_notification
from apps.notifications.services_extra import (
    notify_application_assigned,
    notify_ticket_assigned,
    send_application_status_update,
)

from .models import User


# ── Auth helpers ─────────────────────────────────────────────────────────────

def _require_admin(request):
    if not request.user.is_authenticated or not getattr(request.user, "is_admin_user", False):
        return redirect("administration:login")
    return None


def _require_roles(request, roles):
    if request.user.role not in roles and not request.user.is_superuser:
        return HttpResponseForbidden("You do not have permission to access this resource.")
    return None


APPLICATION_ACCESS_ROLES = {
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
    User.Role.PRODUCT_MANAGER,
    User.Role.APPLICATION_OFFICER,
    User.Role.BRANCH_MANAGER,
}
CUSTOMER_ACCESS_ROLES = APPLICATION_ACCESS_ROLES | {User.Role.CUSTOMER_SUPPORT}
ENQUIRY_ACCESS_ROLES = APPLICATION_ACCESS_ROLES | {User.Role.CUSTOMER_SUPPORT}


def _deny(request, text="You do not have permission to perform that action."):
    messages.error(request, text)
    return redirect("administration:dashboard")


def _applications_in_scope(user):
    queryset = apply_branch_scope(
        LoanApplication.objects,
        user,
        ("preferred_branch", "assigned_branch"),
        ("assigned_officer",),
    )
    if user.role == User.Role.APPLICATION_OFFICER:
        queryset = queryset.filter(assigned_officer=user)
    return queryset


def _customers_in_scope(user):
    queryset = apply_branch_scope(
        Customer.objects,
        user,
        (
            "preferred_branch",
            "applications__preferred_branch",
            "applications__assigned_branch",
        ),
        ("assigned_officer", "applications__assigned_officer"),
    )
    if user.role == User.Role.APPLICATION_OFFICER:
        queryset = queryset.filter(
            Q(assigned_officer=user) | Q(applications__assigned_officer=user)
        ).distinct()
    return queryset


def _tickets_in_scope(user):
    return apply_branch_scope(
        SupportTicket.objects,
        user,
        ("branch",),
        ("assigned_officer",),
    )


def _enquiries_in_scope(user):
    return apply_branch_scope(
        ContactEnquiry.objects,
        user,
        ("preferred_branch",),
        ("assigned_to",),
    )


def _application_in_scope(application, user):
    """Branch managers may only act on records in their branch or assigned to them."""
    if user.role != User.Role.BRANCH_MANAGER:
        return True
    branch = branch_scope(user)
    if branch is None:
        return False
    return (
        application.preferred_branch_id == branch.pk
        or application.assigned_branch_id == branch.pk
        or application.assigned_officer_id == user.pk
    )


# ══════════════════════════════════════════════════════════════════════════════
# APPLICATIONS
# ══════════════════════════════════════════════════════════════════════════════

def applications_list(request):
    guard = _require_admin(request)
    if guard:
        return guard
    denied = _require_roles(request, APPLICATION_ACCESS_ROLES)
    if denied:
        return denied

    qs = _applications_in_scope(request.user).select_related(
        "product", "preferred_branch", "assigned_officer"
    )

    status = request.GET.get("status", "")
    q = request.GET.get("q", "")
    product_id = request.GET.get("product", "")

    if status:
        qs = qs.filter(status=status)
    if product_id:
        qs = qs.filter(product_id=product_id)
    if q:
        qs = qs.filter(
            Q(reference__icontains=q) |
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q) |
            Q(phone__icontains=q)
        )

    qs = qs.order_by("-submitted_at")
    paginator = Paginator(qs, 25)
    page = paginator.get_page(request.GET.get("page", 1))

    base_counts = _applications_in_scope(request.user)
    status_counts = {
        s.value: base_counts.filter(status=s.value).count()
        for s in LoanApplication.Status
    }
    total_all = sum(status_counts.values())

    status_tabs = [
        {"value": val, "label": label, "count": status_counts.get(val, 0)}
        for val, label in LoanApplication.Status.choices
    ]

    return render(request, "administration/applications/list.html", {
        "page_obj": page,
        "applications": page.object_list,
        "status_filter": status,
        "query": q,
        "products": Product.objects.filter(status=Product.Status.PUBLISHED),
        "product_filter": product_id,
        "status_tabs": status_tabs,
        "total_all": total_all,
        "total": paginator.count,
    })


def application_detail(request, pk):
    guard = _require_admin(request)
    if guard:
        return guard
    denied = _require_roles(request, APPLICATION_ACCESS_ROLES)
    if denied:
        return denied

    app = get_object_or_404(_applications_in_scope(request.user), pk=pk)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "update_status":
            new_status = request.POST.get("status")
            if new_status and new_status != app.status:
                if not can_transition(app.status, new_status):
                    messages.error(
                        request,
                        f"Moving from {app.get_status_display()} to {new_status} is not a permitted workflow transition.",
                    )
                elif new_status in DECISION_STATUSES and not can_decide_applications(request.user):
                    messages.error(request, "Only authorised decision-makers may record approvals or declines.")
                else:
                    old_status = app.status
                    app.status = new_status
                    if new_status == LoanApplication.Status.CLOSED:
                        app.closed_at = timezone.now()
                        app.closed_by = request.user
                    app.save(update_fields=["status", "updated_at", "closed_at", "closed_by"])
                    ApplicationActivity.objects.create(
                        application=app,
                        activity_type=ApplicationActivity.ActivityType.STATUS_CHANGED,
                        description=f"Status changed from {old_status} to {new_status}.",
                        performed_by=request.user,
                        previous_status=old_status,
                        new_status=new_status,
                    )
                    log_action(
                        user=request.user,
                        action=AuditLog.Action.STATUS_CHANGE,
                        description=f"{app.reference}: {old_status} → {new_status}",
                        obj=app,
                        request=request,
                    )
                    send_application_status_update(app, old_status)
                    messages.success(request, "Status updated.")

        elif action == "add_note":
            note_text = request.POST.get("note", "").strip()
            if note_text:
                ApplicationActivity.objects.create(
                    application=app,
                    activity_type=ApplicationActivity.ActivityType.NOTE_ADDED,
                    description=note_text,
                    performed_by=request.user,
                )
                messages.success(request, "Note added.")

        elif action == "assign":
            if not can_assign_applications(request.user):
                return _deny(request, "You may not reassign applications.")
            officer_id = request.POST.get("officer_id")
            officer = User.objects.filter(
                pk=officer_id,
                is_active=True,
                role__in=[
                    User.Role.APPLICATION_OFFICER,
                    User.Role.BRANCH_MANAGER,
                    User.Role.SUPER_ADMIN,
                    User.Role.SYSTEM_ADMIN,
                ],
            ).first() if officer_id else None
            if officer:
                if not _application_in_scope(app, officer):
                    return _deny(request, "You may not assign this application to an officer in another branch.")
                app.assigned_officer = officer
                app.save(update_fields=["assigned_officer", "updated_at"])
                ApplicationActivity.objects.create(
                    application=app,
                    activity_type=ApplicationActivity.ActivityType.ASSIGNED,
                    description=f"Assigned to {officer.get_full_name()}.",
                    performed_by=request.user,
                )
                log_action(
                    user=request.user,
                    action=AuditLog.Action.UPDATE,
                    description=f"{app.reference} assigned to {officer.get_full_name()}",
                    obj=app,
                    request=request,
                )
                notify_application_assigned(app)
                messages.success(request, f"Assigned to {officer.get_full_name()}.")
            else:
                messages.error(request, "Select an active application officer.")

        elif action == "follow_up":
            form = FollowUpForm(request.POST)
            if form.is_valid():
                follow_up = FollowUp.objects.create(
                    application=app,
                    officer=request.user,
                    contact_method=form.cleaned_data["contact_method"],
                    outcome=form.cleaned_data["outcome"],
                    notes=form.cleaned_data.get("notes", ""),
                    next_follow_up_date=form.cleaned_data.get("next_follow_up_date"),
                )
                from apps.tasks.services import create_follow_up_task
                create_follow_up_task(follow_up)
                ApplicationActivity.objects.create(
                    application=app,
                    activity_type=ApplicationActivity.ActivityType.FOLLOW_UP,
                    description=f"Follow-up ({form.cleaned_data['contact_method']}): {dict(FollowUpForm.OUTCOME_CHOICES).get(form.cleaned_data['outcome'])}",
                    performed_by=request.user,
                )
                messages.success(request, "Follow-up recorded.")

        elif action == "upload_document":
            if not can_manage_tickets(request.user) and request.user.role not in {
                User.Role.APPLICATION_OFFICER, User.Role.BRANCH_MANAGER,
                User.Role.SUPER_ADMIN, User.Role.SYSTEM_ADMIN,
            }:
                return _deny(request, "You may not upload application documents.")
            upload_form = DocumentUploadForm(request.POST, request.FILES)
            if upload_form.is_valid():
                upload = upload_form.cleaned_data["file"]
                doc = ApplicationDocument(
                    application=app,
                    document_type=upload_form.cleaned_data["document_type"],
                    uploaded_by=request.user,
                )
                # Save into private storage with an unpredictable name
                import os, uuid
                ext = os.path.splitext(upload.name)[1].lower()
                safe_name = f"{uuid.uuid4().hex}{ext}"
                doc.file.save(safe_name, upload, save=False)
                doc.file_name = upload.name[:300]
                doc.save()
                ApplicationActivity.objects.create(
                    application=app,
                    activity_type=ApplicationActivity.ActivityType.DOCUMENT_ADDED,
                    description=f"Document uploaded: {doc.document_type}",
                    performed_by=request.user,
                )
                log_action(
                    user=request.user,
                    action=AuditLog.Action.UPDATE,
                    description=f"Document {doc.document_type} uploaded for {app.reference}",
                    obj=app,
                    request=request,
                )
                messages.success(request, "Document stored in private storage.")
            else:
                for errs in upload_form.errors.values():
                    for err in errs:
                        messages.error(request, err)

        elif action == "verify_document":
            doc = app.documents.filter(pk=request.POST.get("document_id")).first()
            if doc:
                new_status = request.POST.get("verification_status", "")
                if new_status in dict(ApplicationDocument.VerificationStatus.choices):
                    doc.verification_status = new_status
                    doc.reviewer = request.user
                    doc.reviewed_at = timezone.now()
                    doc.review_notes = request.POST.get("review_notes", "")
                    doc.save()
                    ApplicationActivity.objects.create(
                        application=app,
                        activity_type=ApplicationActivity.ActivityType.DOCUMENT_REVIEWED,
                        description=f"Document '{doc.document_type}' marked {doc.get_verification_status_display()}",
                        performed_by=request.user,
                    )
                    messages.success(request, "Document review saved.")

        if (
            action == "assign"
            and request.user.role == User.Role.APPLICATION_OFFICER
            and app.assigned_officer_id != request.user.pk
        ):
            return redirect("administration:applications_list")
        return redirect("administration:applications_detail", pk=pk)

    activities = app.activities.order_by("-created_at")[:20]
    follow_ups = app.follow_ups.select_related("officer").order_by("-created_at")[:10]
    documents = app.documents.order_by("uploaded_at")
    officers = User.objects.filter(
        is_active=True,
        role__in=[
            User.Role.APPLICATION_OFFICER,
            User.Role.BRANCH_MANAGER,
            User.Role.SUPER_ADMIN,
            User.Role.SYSTEM_ADMIN,
        ],
    )

    # Permitted next statuses drive the dropdown options server-side
    permitted_statuses = sorted(ALLOWED_TRANSITIONS.get(app.status, set()))
    if not can_decide_applications(request.user):
        permitted_statuses = [s for s in permitted_statuses if s not in DECISION_STATUSES]

    return render(request, "administration/applications/detail.html", {
        "app": app,
        "activities": activities,
        "follow_ups": follow_ups,
        "documents": documents,
        "status_choices": LoanApplication.Status.choices,
        "permitted_statuses": permitted_statuses,
        "officers": officers,
        "follow_up_form": FollowUpForm(),
        "upload_form": DocumentUploadForm(),
    })


def application_document_download(request, pk):
    """Serve a privately stored document to authorised staff only."""
    guard = _require_admin(request)
    if guard:
        return guard
    denied = _require_roles(request, APPLICATION_ACCESS_ROLES)
    if denied:
        return denied

    doc = get_object_or_404(
        ApplicationDocument.objects.select_related("application").filter(
            application__in=_applications_in_scope(request.user)
        ),
        pk=pk,
    )
    app = doc.application

    log_action(
        user=request.user,
        action=AuditLog.Action.DOCUMENT_ACCESS,
        description=f"Downloaded {doc.document_type} for {app.reference}",
        obj=app,
        request=request,
    )

    storage = FileSystemStorage(location=settings.PRIVATE_STORAGE_ROOT)
    try:
        handle = storage.open(doc.file.name)
    except (FileNotFoundError, OSError):
        raise Http404("Document file is missing.")

    safe_filename = os.path.basename(doc.file_name or "document")
    safe_filename = smart_str(safe_filename)
    content_type = mimetypes.guess_type(safe_filename)[0] or "application/octet-stream"
    response = FileResponse(
        handle,
        as_attachment=True,
        filename=safe_filename,
        content_type=content_type,
    )
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "private, no-store, max-age=0"
    response["Pragma"] = "no-cache"
    return response


# ══════════════════════════════════════════════════════════════════════════════
# CUSTOMERS
# ══════════════════════════════════════════════════════════════════════════════

def customers_list(request):
    guard = _require_admin(request)
    if guard:
        return guard
    denied = _require_roles(request, CUSTOMER_ACCESS_ROLES)
    if denied:
        return denied

    qs = _customers_in_scope(request.user).select_related("preferred_branch", "assigned_officer")
    q = request.GET.get("q", "")
    if q:
        qs = qs.filter(
            Q(customer_number__icontains=q) |
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q) |
            Q(phone__icontains=q) |
            Q(email__icontains=q)
        )
    qs = qs.order_by("-created_at")
    paginator = Paginator(qs, 25)
    page = paginator.get_page(request.GET.get("page", 1))

    return render(request, "administration/customers/list.html", {
        "page_obj": page,
        "customers": page.object_list,
        "query": q,
        "total": paginator.count,
    })


def customer_detail(request, pk):
    guard = _require_admin(request)
    if guard:
        return guard
    denied = _require_roles(request, CUSTOMER_ACCESS_ROLES)
    if denied:
        return denied

    customer = get_object_or_404(_customers_in_scope(request.user), pk=pk)
    applications = apply_branch_scope(
        customer.applications.select_related("product"),
        request.user,
        ("preferred_branch", "assigned_branch"),
        ("assigned_officer",),
    ).order_by("-submitted_at")
    notes = customer.notes.select_related("author").order_by("-created_at")
    if request.user.role == User.Role.BRANCH_MANAGER:
        user_branch = branch_scope(request.user)
        notes = notes.filter(Q(author=request.user) | Q(author__branch=user_branch))
    tickets = apply_branch_scope(
        customer.tickets,
        request.user,
        ("branch",),
        ("assigned_officer",),
    ).order_by("-created_at")

    if request.method == "POST" and request.POST.get("action") == "add_note":
        note_text = request.POST.get("note", "").strip()
        if note_text:
            CustomerNote.objects.create(
                customer=customer,
                author=request.user,
                content=note_text,
            )
            messages.success(request, "Note added.")
        return redirect("administration:customers_detail", pk=pk)

    return render(request, "administration/customers/detail.html", {
        "customer": customer,
        "applications": applications,
        "notes": notes,
        "tickets": tickets,
    })


# ══════════════════════════════════════════════════════════════════════════════
# PRODUCTS — CRUD + publishing workflow
# ══════════════════════════════════════════════════════════════════════════════

PRODUCT_ACTION_LABELS = {
    "submit": ("submit_for_review", Product.Status.PENDING_REVIEW),
    "approve": ("approve", Product.Status.APPROVED),
    "return": ("return_for_revision", Product.Status.DRAFT),
    "publish": ("publish", Product.Status.PUBLISHED),
    "suspend": ("suspend", Product.Status.SUSPENDED),
    "resume": ("resume", Product.Status.PUBLISHED),
    "archive": ("archive", Product.Status.ARCHIVED),
}


def product_categories(request):
    guard = _require_admin(request)
    if guard:
        return guard
    if not can_edit_products(request.user):
        return _deny(request, "You may not manage product categories.")

    category = None
    if request.method == "POST":
        category_id = request.POST.get("category_id")
        if category_id:
            category = get_object_or_404(ProductCategory, pk=category_id)
        action = request.POST.get("action")
        if (
            action not in {"create", "save"}
            or (action == "create" and category is not None)
            or (action == "save" and category is None)
        ):
            messages.error(request, "Choose a valid category action.")
            return redirect("administration:product_categories")

        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            if (
                category
                and not form.cleaned_data["is_active"]
                and Product.objects.filter(
                    category=category,
                    status=Product.Status.PUBLISHED,
                ).exists()
            ):
                form.add_error(
                    "is_active",
                    "Move or unpublish this category's live products before archiving it.",
                )
            else:
                category = form.save()
                log_action(
                    user=request.user,
                    action=AuditLog.Action.UPDATE if category_id else AuditLog.Action.CREATE,
                    description=f"Product category saved: {category.name}",
                    obj=category,
                    request=request,
                )
                messages.success(request, f"Category '{category.name}' saved.")
                return redirect("administration:product_categories")
    else:
        category_id = request.GET.get("edit")
        if category_id:
            category = get_object_or_404(ProductCategory, pk=category_id)
        form = CategoryForm(instance=category)

    return render(request, "administration/products/categories.html", {
        "categories": ProductCategory.objects.annotate(
            product_count=Count("products")
        ).order_by("display_order", "name"),
        "category": category,
        "form": form,
    })


def products_list(request):
    guard = _require_admin(request)
    if guard:
        return guard

    qs = Product.objects.select_related("category").order_by("display_order", "name")
    status = request.GET.get("status", "")
    if status:
        qs = qs.filter(status=status)

    return render(request, "administration/products/list.html", {
        "products": qs,
        "status_choices": Product.Status.choices,
        "status_filter": status,
        "categories": ProductCategory.objects.all(),
        "can_edit": can_edit_products(request.user),
        "can_review": can_review_products(request.user),
        "can_publish": can_publish_products(request.user),
    })


def _product_guard(request, product=None):
    """Common POST-action handling for product create/edit."""
    action = request.POST.get("action")

    if action == "save":
        return "save", None
    if action in {
        "add_fee",
        "save_fee",
        "delete_fee",
        "add_requirement",
        "save_requirement",
        "delete_requirement",
    }:
        return None, None

    if action not in PRODUCT_ACTION_LABELS:
        messages.error(request, "Unknown product action.")
        return None, redirect("administration:products_list")

    verb, target_status = PRODUCT_ACTION_LABELS[action]

    if action == "submit" and not can_edit_products(request.user):
        return None, _deny(request, "You may not submit products for review.")
    if action in ("approve", "return") and not can_review_products(request.user):
        return None, _deny(request, "You may not review product changes.")
    if action in ("publish", "suspend", "resume", "archive") and not can_publish_products(request.user):
        return None, _deny(request, "Only authorised administrators may change product publication.")

    if product is not None and not product_can_transition(product.status, target_status):
        messages.error(
            request,
            f"Publishing workflow does not allow moving this product to '{target_status}'.",
        )
        return None, redirect("administration:products_edit", pk=product.pk)

    return verb, None


def products_create(request):
    guard = _require_admin(request)
    if guard:
        return guard
    if not can_edit_products(request.user):
        return _deny(request, "You may not create financial products.")

    if request.method == "POST":
        verb, blocked = _product_guard(request)
        if blocked:
            return blocked

        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.status = Product.Status.DRAFT
            product.save()
            log_action(
                user=request.user,
                action=AuditLog.Action.CREATE,
                description=f"Product created (draft): {product.name}",
                obj=product,
                request=request,
            )
            if verb == "submit_for_review":
                product.status = Product.Status.PENDING_REVIEW
                product.save(update_fields=["status"])
                messages.success(request, "Product created and submitted for review.")
            else:
                messages.success(request, "Product saved as draft.")
            return redirect("administration:products_edit", pk=product.pk)
    else:
        form = ProductForm()

    return render(request, "administration/products/form.html", {
        "form": form,
        "product": None,
        "fees": [],
        "requirements": [],
        "fee_form": ProductFeeForm(),
        "requirement_form": ProductRequirementForm(),
    })


def products_edit(request, pk):
    guard = _require_admin(request)
    if guard:
        return guard

    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        verb, blocked = _product_guard(request, product)
        if blocked:
            return blocked

        if verb == "save":
            if not can_edit_products(request.user) and not can_review_products(request.user):
                return _deny(request, "You may not edit financial products.")
            form = ProductForm(request.POST, request.FILES, instance=product)
            if form.is_valid():
                # Material changes pull a published product back to review
                if product.status == Product.Status.PUBLISHED:
                    updated = form.save(commit=False)
                    material = any(
                        getattr(updated, f) != getattr(product, f)
                        for f in ("interest_rate", "interest_type",
                                  "minimum_amount", "maximum_amount",
                                  "minimum_term", "maximum_term")
                    )
                    if material and not can_publish_products(request.user):
                        messages.error(request, "Material term changes to a published product must be submitted for review.")
                        return render(
                            request,
                            "administration/products/form.html",
                            _product_ctx(product, form, user=request.user),
                        )
                    form.save()
                    if material:
                        product.status = Product.Status.PENDING_REVIEW
                        product.save(update_fields=["status"])
                        messages.warning(request, "Saved. Material changes placed the product back into review.")
                    else:
                        messages.success(request, "Product saved.")
                else:
                    form.save()
                    messages.success(request, "Product saved.")
            else:
                messages.error(request, "Please correct the highlighted fields.")
            return render(
                request,
                "administration/products/form.html",
                _product_ctx(product, form, user=request.user),
            )

        elif verb:
            _, target_status = PRODUCT_ACTION_LABELS[
                [k for k, v in PRODUCT_ACTION_LABELS.items() if v[0] == verb][0]
            ]
            product.status = target_status
            if target_status == Product.Status.PUBLISHED:
                product.published_at = timezone.now()
            product.save(update_fields=["status", "published_at", "updated_at"])
            log_action(
                user=request.user,
                action=AuditLog.Action.UPDATE,
                description=f"Product {verb.replace('_', ' ')}: {product.name} → {target_status}",
                obj=product,
                request=request,
            )
            messages.success(request, f"Product {verb.replace('_', ' ')} completed.")
            return redirect("administration:products_edit", pk=product.pk)

        elif request.POST.get("action") == "add_fee":
            if not can_edit_products(request.user) or (
                product.status == Product.Status.PUBLISHED
                and not can_publish_products(request.user)
            ):
                return _deny(request, "You may not configure product fees.")
            fee_form = ProductFeeForm(request.POST)
            if fee_form.is_valid():
                fee = fee_form.save(commit=False)
                fee.product = product
                fee.save()
                log_action(
                    user=request.user,
                    action=AuditLog.Action.CREATE,
                    description=f"Fee added to {product.name}: {fee.name}",
                    obj=product,
                    request=request,
                )
                messages.success(request, "Fee added.")
            else:
                context = _product_ctx(
                    product,
                    ProductForm(instance=product),
                    user=request.user,
                )
                context["fee_form"] = fee_form
                return render(request, "administration/products/form.html", context)
            return redirect("administration:products_edit", pk=product.pk)

        elif request.POST.get("action") == "save_fee":
            if not can_edit_products(request.user) or (
                product.status == Product.Status.PUBLISHED
                and not can_publish_products(request.user)
            ):
                return _deny(request, "You may not configure product fees.")
            fee = get_object_or_404(
                ProductFee,
                pk=request.POST.get("fee_id"),
                product=product,
            )
            fee_form = ProductFeeForm(request.POST, instance=fee)
            if fee_form.is_valid():
                fee = fee_form.save()
                log_action(
                    user=request.user,
                    action=AuditLog.Action.UPDATE,
                    description=f"Fee updated on {product.name}: {fee.name}",
                    obj=product,
                    request=request,
                )
                messages.success(request, f"Fee '{fee.name}' updated.")
                return redirect("administration:products_edit", pk=product.pk)
            context = _product_ctx(
                product,
                ProductForm(instance=product),
                user=request.user,
                fee_form_overrides={fee.pk: fee_form},
            )
            return render(request, "administration/products/form.html", context)

        elif request.POST.get("action") == "delete_fee":
            if not can_edit_products(request.user) or (
                product.status == Product.Status.PUBLISHED
                and not can_publish_products(request.user)
            ):
                return _deny(request, "Only authorised administrators may remove product fees.")
            fee = get_object_or_404(
                ProductFee,
                pk=request.POST.get("fee_id"),
                product=product,
            )
            fee_name = fee.name
            fee.delete()
            log_action(
                user=request.user,
                action=AuditLog.Action.DELETE,
                description=f"Fee removed from {product.name}: {fee_name}",
                obj=product,
                request=request,
            )
            messages.success(request, "Fee removed.")
            return redirect("administration:products_edit", pk=product.pk)

        elif request.POST.get("action") == "add_requirement":
            if not can_edit_products(request.user) or (
                product.status == Product.Status.PUBLISHED
                and not can_publish_products(request.user)
            ):
                return _deny(request, "You may not change product requirements.")
            req_form = ProductRequirementForm(request.POST)
            if req_form.is_valid():
                req = req_form.save(commit=False)
                req.product = product
                req.save()
                log_action(
                    user=request.user,
                    action=AuditLog.Action.CREATE,
                    description=f"Requirement added to {product.name}: {req.description}",
                    obj=product,
                    request=request,
                )
                messages.success(request, "Requirement added.")
            else:
                context = _product_ctx(
                    product,
                    ProductForm(instance=product),
                    user=request.user,
                )
                context["requirement_form"] = req_form
                return render(request, "administration/products/form.html", context)
            return redirect("administration:products_edit", pk=product.pk)

        elif request.POST.get("action") == "save_requirement":
            if not can_edit_products(request.user) or (
                product.status == Product.Status.PUBLISHED
                and not can_publish_products(request.user)
            ):
                return _deny(request, "You may not change product requirements.")
            requirement = get_object_or_404(
                ProductRequirement,
                pk=request.POST.get("requirement_id"),
                product=product,
            )
            req_form = ProductRequirementForm(request.POST, instance=requirement)
            if req_form.is_valid():
                requirement = req_form.save()
                log_action(
                    user=request.user,
                    action=AuditLog.Action.UPDATE,
                    description=f"Requirement updated on {product.name}: {requirement.description}",
                    obj=product,
                    request=request,
                )
                messages.success(request, "Requirement updated.")
                return redirect("administration:products_edit", pk=product.pk)
            context = _product_ctx(
                product,
                ProductForm(instance=product),
                user=request.user,
                requirement_form_overrides={requirement.pk: req_form},
            )
            return render(request, "administration/products/form.html", context)

        elif request.POST.get("action") == "delete_requirement":
            if not can_edit_products(request.user) or (
                product.status == Product.Status.PUBLISHED
                and not can_publish_products(request.user)
            ):
                return _deny(request, "You may not remove product requirements.")
            requirement = get_object_or_404(
                ProductRequirement,
                pk=request.POST.get("requirement_id"),
                product=product,
            )
            description = requirement.description
            requirement.delete()
            log_action(
                user=request.user,
                action=AuditLog.Action.DELETE,
                description=f"Requirement removed from {product.name}: {description}",
                obj=product,
                request=request,
            )
            messages.success(request, "Requirement removed.")
            return redirect("administration:products_edit", pk=product.pk)

    form = ProductForm(instance=product)
    return render(
        request,
        "administration/products/form.html",
        _product_ctx(product, form, user=request.user),
    )


def _product_ctx(
    product,
    form,
    user,
    fee_form_overrides=None,
    requirement_form_overrides=None,
):
    fees = list(product.fees.all()) if product else []
    requirements = list(product.product_requirements.all()) if product else []
    return {
        "form": form,
        "product": product,
        "fees": fees,
        "requirements": requirements,
        "fee_forms": [
            (fee, (fee_form_overrides or {}).get(fee.pk) or ProductFeeForm(instance=fee))
            for fee in fees
        ],
        "requirement_forms": [
            (
                requirement,
                (requirement_form_overrides or {}).get(requirement.pk)
                or ProductRequirementForm(instance=requirement),
            )
            for requirement in requirements
        ],
        "can_edit": can_edit_products(user),
        "can_review": can_review_products(user),
        "can_publish": can_publish_products(user),
        "can_manage_terms": bool(
            product
            and can_edit_products(user)
            and (
                product.status != Product.Status.PUBLISHED
                or can_publish_products(user)
            )
        ),
        "fee_form": ProductFeeForm(),
        "requirement_form": ProductRequirementForm(),
    }


# ══════════════════════════════════════════════════════════════════════════════
# SUPPORT TICKETS
# ══════════════════════════════════════════════════════════════════════════════

def support_list(request):
    guard = _require_admin(request)
    if guard:
        return guard
    if not can_manage_tickets(request.user):
        return HttpResponseForbidden("You do not have permission to access support tickets.")

    qs = _tickets_in_scope(request.user).select_related("assigned_officer", "branch", "customer")
    status = request.GET.get("status", "")
    q = request.GET.get("q", "")
    if status:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(Q(reference__icontains=q) | Q(name__icontains=q) | Q(subject__icontains=q))
    qs = qs.order_by("-created_at")
    paginator = Paginator(qs, 25)
    page = paginator.get_page(request.GET.get("page", 1))

    return render(request, "administration/support/list.html", {
        "page_obj": page,
        "tickets": page.object_list,
        "status_choices": SupportTicket.Status.choices,
        "status_filter": status,
        "query": q,
    })


def ticket_detail(request, pk):
    guard = _require_admin(request)
    if guard:
        return guard
    if not can_manage_tickets(request.user):
        return HttpResponseForbidden("You do not have permission to manage support tickets.")

    ticket = get_object_or_404(_tickets_in_scope(request.user), pk=pk)
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "reply":
            form = TicketReplyForm(request.POST)
            if form.is_valid():
                SupportMessage.objects.create(
                    ticket=ticket,
                    author=request.user,
                    is_customer_message=False,
                    is_internal_note=False,
                    content=form.cleaned_data["message"],
                )
                messages.success(request, "Reply sent to the customer.")
                recipient = ticket.email or (
                    ticket.customer.email if ticket.customer else ""
                )
                if recipient:
                    send_email_notification(
                        "ticket_reply",
                        recipient,
                        {
                            "name": ticket.name,
                            "reference": ticket.reference,
                            "subject": ticket.subject,
                            "message": form.cleaned_data["message"],
                        },
                    )

        elif action == "internal_note":
            form = InternalNoteForm(request.POST)
            if form.is_valid():
                SupportMessage.objects.create(
                    ticket=ticket,
                    author=request.user,
                    is_customer_message=False,
                    is_internal_note=True,
                    content=form.cleaned_data["note"],
                )
                messages.success(request, "Internal note added.")

        elif action == "update":
            new_status = request.POST.get("status")
            if new_status in dict(SupportTicket.Status.choices):
                ticket.status = new_status
                if new_status == SupportTicket.Status.RESOLVED:
                    ticket.resolved_at = timezone.now()
                ticket.save(update_fields=["status", "resolved_at", "updated_at"])
                log_action(
                    user=request.user,
                    action=AuditLog.Action.STATUS_CHANGE,
                    description=f"Ticket {ticket.reference} → {new_status}",
                    obj=ticket,
                    request=request,
                )
            new_priority = request.POST.get("priority")
            if new_priority in dict(SupportTicket.Priority.choices):
                ticket.priority = new_priority
                ticket.save(update_fields=["priority", "updated_at"])
            officer_id = request.POST.get("officer_id")
            officer = User.objects.filter(
                pk=officer_id,
                is_active=True,
                role__in=[
                    User.Role.CUSTOMER_SUPPORT,
                    User.Role.BRANCH_MANAGER,
                    User.Role.SUPER_ADMIN,
                    User.Role.SYSTEM_ADMIN,
                ],
            ).first() if officer_id else None
            if officer:
                officer_branch = branch_scope(officer)
                if officer.role == User.Role.BRANCH_MANAGER and officer_branch is None:
                    return _deny(request, "Assign a branch to that officer before assigning tickets.")
                if officer_branch and ticket.branch_id != officer_branch.pk:
                    return _deny(request, "You may not assign this ticket to an officer in another branch.")
                officer_changed = ticket.assigned_officer_id != officer.pk
                ticket.assigned_officer = officer
                ticket.status = SupportTicket.Status.ASSIGNED
                ticket.save(update_fields=["assigned_officer", "status", "updated_at"])
                if officer_changed:
                    notify_ticket_assigned(ticket)
            elif officer_id:
                messages.error(request, "Select an active customer support officer.")
            messages.success(request, "Ticket updated.")

        return redirect("administration:ticket_detail", pk=pk)

    messages_thread = ticket.messages.order_by("created_at")
    officers = User.objects.filter(
        is_active=True,
        role__in=[User.Role.CUSTOMER_SUPPORT, User.Role.BRANCH_MANAGER,
                  User.Role.SUPER_ADMIN, User.Role.SYSTEM_ADMIN],
    )
    return render(request, "administration/support/detail.html", {
        "ticket": ticket,
        "messages": messages_thread,
        "reply_form": TicketReplyForm(),
        "note_form": InternalNoteForm(),
        "status_choices": SupportTicket.Status.choices,
        "priority_choices": SupportTicket.Priority.choices,
        "officers": officers,
    })


# ══════════════════════════════════════════════════════════════════════════════
# CONTACT ENQUIRIES
# ══════════════════════════════════════════════════════════════════════════════

def branches_list(request):
    guard = _require_admin(request)
    if guard:
        return guard
    if request.user.role not in {
        User.Role.SUPER_ADMIN, User.Role.SYSTEM_ADMIN, User.Role.BRANCH_MANAGER,
    } and not request.user.is_superuser:
        return HttpResponseForbidden("You do not have permission to view branch administration.")

    from apps.branches.models import Branch
    from apps.branches.forms import BranchForm

    q = request.GET.get("q", "")
    qs = Branch.objects.order_by("county", "town", "name")
    if request.user.role == User.Role.BRANCH_MANAGER:
        user_branch = branch_scope(request.user)
        qs = qs.filter(pk=user_branch.pk) if user_branch else qs.none()
    if q:
        from django.db.models import Q
        qs = qs.filter(Q(name__icontains=q) | Q(town__icontains=q) | Q(county__icontains=q))

    return render(request, "administration/branches/list.html", {
        "branches": qs, "query": q, "total": qs.count(),
    })


def branch_create(request):
    guard = _require_admin(request)
    if guard:
        return guard
    if request.user.role not in (User.Role.SUPER_ADMIN, User.Role.SYSTEM_ADMIN):
        return _deny(request, "You may not create branches.")

    from apps.branches.forms import BranchForm
    if request.method == "POST":
        form = BranchForm(request.POST, request.FILES)
        if form.is_valid():
            branch = form.save()
            log_action(user=request.user, action=AuditLog.Action.CREATE,
                       description=f"Branch created: {branch.name}", obj=branch, request=request)
            messages.success(request, f"Branch '{branch.name}' created.")
            return redirect("administration:branch_edit", pk=branch.pk)
    else:
        form = BranchForm()
    return render(request, "administration/branches/form.html", {"form": form, "branch": None})


def branch_edit(request, pk):
    guard = _require_admin(request)
    if guard:
        return guard
    if request.user.role not in {
        User.Role.SUPER_ADMIN, User.Role.SYSTEM_ADMIN, User.Role.BRANCH_MANAGER,
    } and not request.user.is_superuser:
        return HttpResponseForbidden("You do not have permission to edit branches.")

    from apps.branches.models import Branch, BranchOperatingHour
    from apps.branches.forms import BranchForm
    branch = get_object_or_404(Branch, pk=pk)

    user_branch = branch_scope(request.user)
    if request.user.role == User.Role.BRANCH_MANAGER and (
        user_branch is None or user_branch.pk != branch.pk
    ):
        return _deny(request, "You may only manage your own branch.")

    if request.method == "POST":
        action = request.POST.get("action", "save")

        if action == "save_hours":
            # Update or create operating hours for each day 0-6
            for day in range(7):
                is_closed = f"closed_{day}" in request.POST
                opening = request.POST.get(f"opening_{day}", "").strip() or None
                closing = request.POST.get(f"closing_{day}", "").strip() or None
                BranchOperatingHour.objects.update_or_create(
                    branch=branch,
                    day_of_week=day,
                    defaults={
                        "is_closed": is_closed,
                        "opening_time": None if is_closed else opening,
                        "closing_time": None if is_closed else closing,
                    },
                )
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"Operating hours updated: {branch.name}", obj=branch, request=request)
            messages.success(request, "Operating hours saved.")
            return redirect("administration:branch_edit", pk=pk)

        form = BranchForm(request.POST, request.FILES, instance=branch)
        if form.is_valid():
            form.save()
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"Branch updated: {branch.name}", obj=branch, request=request)
            messages.success(request, "Branch saved.")
        return render(request, "administration/branches/form.html", {
            "form": form,
            "branch": branch,
            "hours": _prepare_hours(branch),
        })

    form = BranchForm(instance=branch)
    return render(request, "administration/branches/form.html", {
        "form": form,
        "branch": branch,
        "hours": _prepare_hours(branch),
    })


def _prepare_hours(branch):
    """Return a list of 7 day entries with current times for the form."""
    from apps.branches.models import BranchOperatingHour
    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    existing = {h.day_of_week: h for h in BranchOperatingHour.objects.filter(branch=branch)}
    rows = []
    for day in range(7):
        h = existing.get(day)
        rows.append({
            "day": day,
            "name": day_names[day],
            "is_closed": h.is_closed if h else False,
            "opening": h.opening_time.strftime("%H:%M") if h and h.opening_time else "08:00",
            "closing": h.closing_time.strftime("%H:%M") if h and h.closing_time else "17:00",
        })
    return rows


def enquiries_list(request):
    guard = _require_admin(request)
    if guard:
        return guard
    denied = _require_roles(request, ENQUIRY_ACCESS_ROLES)
    if denied:
        return denied

    qs = _enquiries_in_scope(request.user).select_related("assigned_to").order_by("-created_at")
    status = request.GET.get("status", "")
    query = request.GET.get("q", "")
    if status:
        qs = qs.filter(status=status)
    if query:
        qs = qs.filter(
            Q(reference__icontains=query)
            | Q(full_name__icontains=query)
            | Q(phone__icontains=query)
            | Q(subject__icontains=query)
        )
    paginator = Paginator(qs, 25)
    page = paginator.get_page(request.GET.get("page", 1))

    return render(request, "administration/enquiries/list.html", {
        "page_obj": page,
        "enquiries": page.object_list,
        "status_choices": ContactEnquiry.Status.choices,
        "status_filter": status,
        "query": query,
    })


def enquiry_detail(request, pk):
    guard = _require_admin(request)
    if guard:
        return guard
    denied = _require_roles(request, ENQUIRY_ACCESS_ROLES)
    if denied:
        return denied

    enquiry = get_object_or_404(
        _enquiries_in_scope(request.user).select_related("preferred_branch", "assigned_to"),
        pk=pk,
    )

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "update":
            status = request.POST.get("status", "")
            if status not in dict(ContactEnquiry.Status.choices):
                messages.error(request, "Select a valid enquiry status.")
            else:
                previous_status = enquiry.status
                enquiry.status = status
                if previous_status != status:
                    log_action(
                        user=request.user,
                        action=AuditLog.Action.STATUS_CHANGE,
                        description=f"Enquiry {enquiry.reference}: {previous_status} → {status}",
                        obj=enquiry,
                        request=request,
                    )

                assigned_id = request.POST.get("assigned_to", "")
                assignee = None
                if assigned_id:
                    assignee = User.objects.filter(
                        pk=assigned_id,
                        is_active=True,
                        role__in=[
                            User.Role.APPLICATION_OFFICER,
                            User.Role.BRANCH_MANAGER,
                            User.Role.CUSTOMER_SUPPORT,
                            User.Role.SUPER_ADMIN,
                            User.Role.SYSTEM_ADMIN,
                        ],
                    ).first()
                    if not assignee:
                        messages.error(request, "Select an active enquiry officer.")
                        return redirect("administration:enquiries_detail", pk=pk)
                    assignee_branch = branch_scope(assignee)
                    if assignee.role == User.Role.BRANCH_MANAGER and assignee_branch is None:
                        return _deny(request, "Assign a branch to that officer before assigning enquiries.")
                    if assignee_branch and enquiry.preferred_branch_id != assignee_branch.pk:
                        return _deny(request, "You may not assign this enquiry to an officer in another branch.")

                previous_assignee_id = enquiry.assigned_to_id
                enquiry.assigned_to = assignee
                enquiry.save(update_fields=["status", "assigned_to", "updated_at"])
                if previous_assignee_id != enquiry.assigned_to_id:
                    log_action(
                        user=request.user,
                        action=AuditLog.Action.UPDATE,
                        description=(
                            f"Enquiry {enquiry.reference} assigned to "
                            f"{assignee.get_full_name() if assignee else 'no officer'}"
                        ),
                        obj=enquiry,
                        request=request,
                    )
                messages.success(request, "Enquiry updated.")
        elif action == "add_note":
            note = request.POST.get("note", "").strip()
            if note:
                timestamp = timezone.localtime().strftime("%Y-%m-%d %H:%M")
                entry = f"[{timestamp}] {request.user.get_full_name()}: {note}"
                enquiry.notes = "\n\n".join(filter(None, [enquiry.notes, entry]))
                enquiry.save(update_fields=["notes", "updated_at"])
                log_action(
                    user=request.user,
                    action=AuditLog.Action.UPDATE,
                    description=f"Internal note added to enquiry {enquiry.reference}",
                    obj=enquiry,
                    request=request,
                )
                messages.success(request, "Internal note added.")
        return redirect("administration:enquiries_detail", pk=pk)

    officers = User.objects.filter(
        is_active=True,
        role__in=[
            User.Role.APPLICATION_OFFICER,
            User.Role.BRANCH_MANAGER,
            User.Role.CUSTOMER_SUPPORT,
            User.Role.SUPER_ADMIN,
            User.Role.SYSTEM_ADMIN,
        ],
    )
    return render(request, "administration/enquiries/detail.html", {
        "enquiry": enquiry,
        "status_choices": ContactEnquiry.Status.choices,
        "officers": officers,
    })
