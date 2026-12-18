"""applications/views.py — Multi-step application form."""

from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView
from django.contrib import messages
from django.db import transaction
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
        "form": form, "step": 1, "total_steps": 5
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
        "form": form, "step": 2, "total_steps": 5
    })


def apply_step3(request):
    """Step 3 — Employment or business details (conditional)."""
    session = _get_session_data(request)
    if not session.get("step2"):
        return redirect("applications:step2")

    product_id = session.get("step1", {}).get("product_id")
    product = Product.objects.filter(pk=product_id).first() if product_id else None
    customer_type = request.GET.get("type", "salaried")

    FormClass = ApplicationStep3BusinessForm if customer_type == "business" else ApplicationStep3SalariedForm

    if request.method == "POST":
        customer_type = request.POST.get("customer_type", "salaried")
        FormClass = ApplicationStep3BusinessForm if customer_type == "business" else ApplicationStep3SalariedForm
        form = FormClass(request.POST)
        if form.is_valid():
            _save_session_data(request, {
                "step3": {**form.cleaned_data, "customer_type": customer_type}
            })
            return redirect("applications:step4")
    else:
        form = FormClass()

    return render(request, "public/applications/step3.html", {
        "form": form, "step": 3, "total_steps": 5,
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
        "form": form, "step": 5, "total_steps": 5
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

    if request.method == "POST":
        try:
            with transaction.atomic():
                step2 = session["step2"]
                step3 = session["step3"]
                step5 = session["step5"]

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
                    customer_type=step3.get("customer_type", "salaried"),
                    employer=step3.get("employer", ""),
                    employment_type=step3.get("employment_type", ""),
                    job_title=step3.get("job_title", ""),
                    monthly_income=step3.get("monthly_income"),
                    business_name=step3.get("business_name", ""),
                    business_type=step3.get("business_type", ""),
                    business_location=step3.get("business_location", ""),
                    years_in_operation=step3.get("years_in_operation", ""),
                    # Consent
                    privacy_acknowledged=step5.get("privacy_acknowledged", False),
                    contact_consent=step5.get("contact_consent", False),
                    marketing_consent=step5.get("marketing_consent", False),
                    channel=LoanApplication.Channel.WEBSITE,
                    status=LoanApplication.Status.NEW,
                )

                # Set preferred branch
                branch_id = step1.get("preferred_branch_id")
                if branch_id:
                    from apps.branches.models import Branch
                    branch = Branch.objects.filter(pk=branch_id).first()
                    if branch:
                        app.preferred_branch = branch

                # Generate reference
                app.reference = generate_reference("KC-APP", LoanApplication)
                app.save()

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

                # Send customer acknowledgement (logged, never blocks the request)
                from apps.notifications.services import send_application_acknowledgement
                from apps.notifications.sms import send_application_sms
                send_application_acknowledgement(app)
                send_application_sms(app)
                from apps.notifications.services_extra import notify_staff_new_application
                notify_staff_new_application(app)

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
                request.session.pop(SESSION_KEY, None)

                return redirect("applications:confirmation", reference=app.reference)

        except Exception as e:
            messages.error(request, "There was a problem submitting your application. Please try again.")

    return render(request, "public/applications/review.html", {
        "session": session,
        "product": product,
        "step": 6,
        "total_steps": 5,
    })


def apply_confirmation(request, reference):
    """Confirmation page displayed after successful submission."""
    app = get_object_or_404(LoanApplication, reference=reference)
    return render(request, "public/applications/confirmation.html", {"application": app})


def _match_or_create_customer(step2, step3):
    """
    Find an existing customer by phone, or create a new record.
    Phone is the primary matching signal — name alone is not sufficient.
    """
    phone = step2["phone"]
    customer = Customer.objects.filter(phone=phone).first()

    if not customer:
        from decimal import Decimal as D
        customer = Customer(
            first_name=step2["first_name"],
            middle_name=step2.get("middle_name", ""),
            last_name=step2["last_name"],
            phone=phone,
            email=step2.get("email", ""),
            county=step2.get("county", ""),
            town=step2.get("town", ""),
            address=step2.get("address", ""),
        )
        customer.save()
        customer.customer_number = generate_reference(
            "KC-CUS", Customer, field_name="customer_number", with_year=False
        )
        customer.save(update_fields=["customer_number"])

    return customer
