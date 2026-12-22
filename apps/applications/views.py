"""applications/views.py — Multi-step application form."""

import logging
import secrets
from decimal import Decimal, InvalidOperation

from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404
from django.views.generic import TemplateView
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.products.models import Product
from apps.customers.models import Customer, CustomerConsent
from apps.core.services import generate_reference, get_client_ip
from .models import LoanApplication, ApplicationActivity
from .forms import (
    ApplicationStep1Form,
    ApplicationStep2Form,
    ApplicationStep3SalariedForm,
    ApplicationStep3BusinessForm,
    ApplicationStep5ConsentForm,
)

SESSION_KEY = "kc_application_data"
CONFIRMATION_SESSION_KEY = "kc_application_confirmation_reference"
logger = logging.getLogger(__name__)


def _get_session_data(request):
    return request.session.get(SESSION_KEY, {})


def _save_session_data(request, data):
    existing = _get_session_data(request)
    existing.update(data)
    request.session[SESSION_KEY] = existing
    request.session.modified = True


def apply_start(request, slug=None):
    """Step 1 — Product selection, optionally pre-selected via slug."""
    initial = {}
    calc_snapshot = {}

    # Handoff from the loan calculator: product, amount, months and the
    # estimate snapshot reference captured server-side at calculation time.
    calc_ref = request.GET.get("calc")
    if calc_ref:
        from apps.calculators.models import CalculationRecord
        record = CalculationRecord.objects.filter(reference=calc_ref).select_related("product").first()
        if record:
            calc_snapshot = {
                "product_id": record.product_id,
                "amount": str(record.principal),
                "months": record.num_instalments,
                "estimated_instalment": str(record.periodic_instalment),
                "calculation_reference": record.reference,
            }
            initial.setdefault("product", record.product_id)
            initial.setdefault("requested_amount", record.principal)
            initial.setdefault("repayment_period", record.num_instalments)

    if slug:
        product = Product.objects.filter(slug=slug, status=Product.Status.PUBLISHED).first()
        if product:
            initial["product"] = product.pk

    if calc_snapshot:
        _save_session_data(request, {"calculator_snapshot": calc_snapshot})

    if request.method == "POST":
        form = ApplicationStep1Form(request.POST)
        if form.is_valid():
            snapshot = _get_session_data(request).get("calculator_snapshot", {})
            try:
                snapshot_matches = (
                    int(snapshot.get("product_id")) == form.cleaned_data["product"].pk
                    and Decimal(snapshot.get("amount")) == form.cleaned_data["requested_amount"]
                    and int(snapshot.get("months")) == form.cleaned_data["repayment_period"]
                )
            except (InvalidOperation, TypeError, ValueError):
                snapshot_matches = False
            if not snapshot_matches:
                session_data = _get_session_data(request)
                session_data.pop("calculator_snapshot", None)
                request.session[SESSION_KEY] = session_data
                request.session.modified = True
                snapshot = {}
            _save_session_data(request, {
                "step1": {
                    "product_id": form.cleaned_data["product"].pk,
                    "requested_amount": str(form.cleaned_data["requested_amount"]),
                    "repayment_period": form.cleaned_data["repayment_period"],
                    "loan_purpose": form.cleaned_data.get("loan_purpose", ""),
                    "preferred_branch_id": (
                        form.cleaned_data["preferred_branch"].pk
                        if form.cleaned_data.get("preferred_branch") else None
                    ),
                    "estimated_instalment": snapshot.get("estimated_instalment", ""),
                    "calculation_reference": snapshot.get("calculation_reference", ""),
                }
            })
            return redirect("applications:step2")
    else:
        form = ApplicationStep1Form(initial=initial)

    return render(request, "public/applications/step1.html", {
        "form": form, "step": 1, "total_steps": 6
    })


def apply_step2(request):
    """Step 2 — Personal information."""
    if not _get_session_data(request).get("step1"):
        return redirect("applications:start")

    if request.method == "POST":
        form = ApplicationStep2Form(request.POST)
        if form.is_valid():
            _save_session_data(request, {"step2": form.cleaned_data})
            return redirect("applications:step3")
    else:
        form = ApplicationStep2Form(initial=_get_session_data(request).get("step2", {}))

    return render(request, "public/applications/step2.html", {
        "form": form, "step": 2, "total_steps": 6
    })


def apply_step3(request):
    """Step 3 — Employment or business details (conditional)."""
    session = _get_session_data(request)
    if not session.get("step2"):
        return redirect("applications:step2")

    product_id = session.get("step1", {}).get("product_id")
    product = Product.objects.filter(pk=product_id).first() if product_id else None
    customer_type = request.GET.get("type", "salaried")
    if customer_type not in {"salaried", "business"}:
        customer_type = "salaried"

    FormClass = ApplicationStep3BusinessForm if customer_type == "business" else ApplicationStep3SalariedForm

    if request.method == "POST":
        customer_type = request.POST.get("customer_type", "salaried")
        if customer_type not in {"salaried", "business"}:
            messages.error(request, "Choose whether you are salaried or a business owner.")
            return redirect("applications:step3")
        FormClass = ApplicationStep3BusinessForm if customer_type == "business" else ApplicationStep3SalariedForm
        form = FormClass(request.POST)
        if form.is_valid():
            step3_data = {
                key: str(value) if isinstance(value, Decimal) else value
                for key, value in form.cleaned_data.items()
            }
            _save_session_data(request, {
                "step3": {**step3_data, "customer_type": customer_type}
            })
            return redirect("applications:step4")
    else:
        form = FormClass()

    return render(request, "public/applications/step3.html", {
        "form": form, "step": 3, "total_steps": 6,
        "customer_type": customer_type, "product": product,
    })


def apply_step5(request):
    """Step 5 — Consent and declaration."""
    session = _get_session_data(request)
    if not session.get("step3"):
        return redirect("applications:step3")
    if request.method == "POST":
        form = ApplicationStep5ConsentForm(request.POST)
        if form.is_valid():
            _save_session_data(request, {"step5": form.cleaned_data})
            return redirect("applications:review")
    else:
        form = ApplicationStep5ConsentForm()

    return render(request, "public/applications/step5.html", {
        "form": form, "step": 5, "total_steps": 6
    })


def apply_review(request):
    """Step 6 — Review all entries before final submission."""
    session = _get_session_data(request)
    required = ["step1", "step2", "step3", "step5"]
    for key in required:
        if not session.get(key):
            return redirect("applications:start")

    step1 = session["step1"]
    product = Product.objects.filter(pk=step1.get("product_id")).first()
    if not product or product.status != Product.Status.PUBLISHED:
        messages.error(request, "The selected product is no longer available.")
        return redirect("applications:start")

    submission_token = session.get("submission_token")
    if not submission_token:
        submission_token = secrets.token_urlsafe(32)
        _save_session_data(request, {"submission_token": submission_token})
        session = _get_session_data(request)

    if request.method == "POST":
        if request.POST.get("submission_token") != submission_token:
            messages.error(request, "This application submission has expired. Please review and submit again.")
            return redirect("applications:review")

        existing = LoanApplication.objects.filter(submission_token=submission_token).first()
        if existing:
            request.session[CONFIRMATION_SESSION_KEY] = existing.reference
            request.session.pop(SESSION_KEY, None)
            return redirect("applications:confirmation", reference=existing.reference)

        try:
            requested_amount = Decimal(step1["requested_amount"])
        except (InvalidOperation, KeyError, TypeError):
            requested_amount = None

        try:
            repayment_period = int(step1["repayment_period"])
        except (KeyError, TypeError, ValueError):
            repayment_period = None

        branch_id = step1.get("preferred_branch_id")
        preferred_branch = None
        if branch_id:
            from apps.branches.models import Branch
            preferred_branch = Branch.objects.filter(pk=branch_id, is_active=True).first()
            if not preferred_branch:
                messages.error(request, "The selected branch is no longer available.")
                return redirect("applications:start")

        step5 = session["step5"]
        if not step5.get("privacy_acknowledged") or not step5.get("contact_consent") or not step5.get("accuracy_declaration"):
            messages.error(request, "You must confirm the privacy notice, contact consent, and accuracy declaration.")
            return redirect("applications:step5")

        if (
            requested_amount is None
            or repayment_period is None
            or requested_amount < product.minimum_amount
            or requested_amount > product.maximum_amount
            or repayment_period < product.minimum_term
            or repayment_period > product.maximum_term
        ):
            messages.error(request, "The selected product limits have changed. Please review your application.")
            return redirect("applications:start")

        try:
            with transaction.atomic():
                step2 = session["step2"]
                step3 = session["step3"]

                # Resolve or create customer
                customer = _match_or_create_customer(step2, step3)

                # Create application
                app = LoanApplication(
                    product=product,
                    customer=customer,
                    # Snapshot personal details
                    first_name=step2["first_name"],
                    middle_name=step2.get("middle_name", ""),
                    last_name=step2["last_name"],
                    phone=step2["phone"],
                    email=step2.get("email", ""),
                    county=step2.get("county", ""),
                    town=step2.get("town", ""),
                    address=step2.get("address", ""),
                    # Product details
                    requested_amount=step1["requested_amount"],
                    repayment_period=step1["repayment_period"],
                    loan_purpose=step1.get("loan_purpose", ""),
                    estimated_instalment=step1.get("estimated_instalment") or None,
                    calculation_reference=step1.get("calculation_reference", ""),
                    # Employment/Business
                    customer_type=(
                        LoanApplication.CustomerType.BUSINESS_OWNER
                        if step3.get("customer_type") == "business"
                        else LoanApplication.CustomerType.SALARIED
                    ),
                    employer=step3.get("employer", ""),
                    employment_type=step3.get("employment_type", ""),
                    job_title=step3.get("job_title", ""),
                    monthly_income=step3.get("monthly_income"),
                    business_name=step3.get("business_name", ""),
                    business_type=step3.get("business_type", ""),
                    business_location=step3.get("business_location", ""),
                    years_in_operation=step3.get("years_in_operation", ""),
                    estimated_revenue=step3.get("estimated_revenue"),
                    # Consent
                    privacy_acknowledged=step5.get("privacy_acknowledged", False),
                    contact_consent=step5.get("contact_consent", False),
                    marketing_consent=step5.get("marketing_consent", False),
                    submission_token=submission_token,
                    channel=LoanApplication.Channel.WEBSITE,
                    status=LoanApplication.Status.NEW,
                )

                # Set preferred branch
                branch_id = step1.get("preferred_branch_id")
                if preferred_branch:
                    app.preferred_branch = preferred_branch

                # Generate reference
                app.reference = generate_reference("KC-APP", LoanApplication)
                app.save()
                from apps.tasks.services import create_application_review_task
                create_application_review_task(app)

                # Record activity
                ApplicationActivity.objects.create(
                    application=app,
                    activity_type=ApplicationActivity.ActivityType.SUBMITTED,
                    description=f"Application submitted via website by {app.get_full_name()}.",
                )

                # Attach documents uploaded in Step 4
                from apps.applications.step4_view import DOC_SESSION_KEY
                from apps.applications.models import ApplicationDocument
                from apps.core.storage import PrivateDocumentStorage
                import uuid as _uuid, os as _os

                wizard_docs = request.session.pop(DOC_SESSION_KEY, [])
                storage = PrivateDocumentStorage()
                for doc_meta in wizard_docs:
                    stored_path = doc_meta.get("stored_path", "")
                    if stored_path and storage.exists(stored_path):
                        ApplicationDocument.objects.create(
                            application=app,
                            document_type=doc_meta.get("document_type", "Document"),
                            file=stored_path,
                            file_name=doc_meta.get("file_name", ""),
                        )
                        ApplicationActivity.objects.create(
                            application=app,
                            activity_type=ApplicationActivity.ActivityType.DOCUMENT_ADDED,
                            description=f"Document uploaded at submission: {doc_meta.get('document_type', '')}",
                        )

                # Dispatch only after the application and consent records commit.
                from apps.notifications.services import send_application_acknowledgement
                from apps.notifications.sms import send_application_sms
                from apps.notifications.services_extra import notify_staff_new_application
                transaction.on_commit(
                    lambda application=app: send_application_acknowledgement(application)
                )
                transaction.on_commit(
                    lambda application=app: send_application_sms(application)
                )
                transaction.on_commit(
                    lambda application=app: notify_staff_new_application(application)
                )

                # Persist the consent snapshot
                CustomerConsent.objects.create(
                    customer=customer,
                    privacy_notice_acknowledged=True,
                    privacy_notice_date=timezone.now(),
                    ip_address=get_client_ip(request),
                )
                if app.marketing_consent:
                    CustomerConsent.objects.create(
                        customer=customer,
                        marketing_email=True,
                        ip_address=get_client_ip(request),
                    )

                # Clear session
                request.session[CONFIRMATION_SESSION_KEY] = app.reference
                request.session.pop(SESSION_KEY, None)

                return redirect("applications:confirmation", reference=app.reference)

        except IntegrityError:
            logger.exception(
                "Application submission violated a database integrity constraint",
                extra={
                    "submission_token": submission_token,
                    "product_id": step1.get("product_id"),
                    "preferred_branch_id": branch_id,
                },
            )
            existing = LoanApplication.objects.filter(submission_token=submission_token).first()
            if existing:
                request.session.pop(SESSION_KEY, None)
                return redirect("applications:confirmation", reference=existing.reference)
            messages.error(request, "There was a problem submitting your application. Please try again.")

    from apps.applications.step4_view import DOC_SESSION_KEY

    return render(request, "public/applications/review.html", {
        "session": session,
        "product": product,
        "wizard_docs": request.session.get(DOC_SESSION_KEY, []),
        "submission_token": submission_token,
        "step": 6,
        "total_steps": 6,
    })


def apply_confirmation(request, reference):
    """Confirmation page displayed after successful submission."""
    if request.session.get(CONFIRMATION_SESSION_KEY) != reference:
        raise Http404
    app = get_object_or_404(LoanApplication, reference=reference)
    return render(request, "public/applications/confirmation.html", {"application": app})


def _match_or_create_customer(step2, step3):
    """
    Find an existing customer by phone, or create a new record.
    Phone is the primary matching signal — name alone is not sufficient.
    """
    phone = step2["phone"]
    customer = Customer.objects.filter(phone=phone).first()
    customer_type = (
        Customer.CustomerType.BUSINESS_OWNER
        if step3.get("customer_type") == "business"
        else Customer.CustomerType.SALARIED
    )

    if not customer:
        customer = Customer(
            first_name=step2["first_name"],
            middle_name=step2.get("middle_name", ""),
            last_name=step2["last_name"],
            phone=phone,
            email=step2.get("email", ""),
            county=step2.get("county", ""),
            town=step2.get("town", ""),
            address=step2.get("address", ""),
            customer_type=customer_type,
            employer=step3.get("employer", ""),
            employment_type=step3.get("employment_type", ""),
            job_title=step3.get("job_title", ""),
            business_name=step3.get("business_name", ""),
            business_type=step3.get("business_type", ""),
            business_location=step3.get("business_location", ""),
        )
        customer.save()
        customer.customer_number = generate_reference(
            "KC-CUS", Customer, field_name="customer_number", with_year=False
        )
        customer.save(update_fields=["customer_number"])
    else:
        updates = {}
        if customer.customer_type == Customer.CustomerType.INDIVIDUAL:
            customer.customer_type = customer_type
            updates["customer_type"] = customer_type
        for field in (
            "email", "county", "town", "address", "employer", "employment_type",
            "job_title", "business_name", "business_type", "business_location",
        ):
            if not getattr(customer, field) and step2.get(field):
                setattr(customer, field, step2[field])
                updates[field] = step2[field]
            elif field in {
                "employer", "employment_type", "job_title", "business_name",
                "business_type", "business_location",
            } and not getattr(customer, field) and step3.get(field):
                setattr(customer, field, step3[field])
                updates[field] = step3[field]
        if updates:
            customer.save(update_fields=[*updates, "updated_at"])

    return customer
