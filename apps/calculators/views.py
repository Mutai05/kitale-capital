"""calculators/views.py — HTMX-powered loan calculator."""

from decimal import Decimal, InvalidOperation
from django.shortcuts import render, get_object_or_404
from django.views.generic import TemplateView
from django.http import HttpResponse

from apps.products.models import Product
from .services import calculate

class CalculatorPageView(TemplateView):
    template_name = "public/calculators/calculator.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["products"] = Product.objects.filter(
            status=Product.Status.PUBLISHED, calculator_enabled=True
        ).order_by("display_order", "name")
        ctx["selected_product_id"] = self.request.GET.get("product", "")
        return ctx


def calculator_estimate(request):
    """
    HTMX endpoint: POST /loan-calculator/estimate/

    Receives product_id, amount, and months.
    Retrieves product config from the database.
    Returns a rendered partial with the calculation result.
    """
    if request.method != "POST":
        return HttpResponse(status=405)

    from apps.core.ratelimit import rate_limit, rate_limit_response
    if rate_limit(request, "calc", limit=30, window=60):
        return rate_limit_response("the calculator")

    errors = {}
    result = None
    product = None
    calculation_reference = ""

    product_id = request.POST.get("product_id")
    amount_raw = request.POST.get("amount", "0")
    months_raw = request.POST.get("months", "12")

    try:
        product = get_object_or_404(
            Product, pk=product_id, status=Product.Status.PUBLISHED, calculator_enabled=True
        )
    except Exception:
        errors["product"] = "Please select a valid product."

    try:
        amount = Decimal(amount_raw.replace(",", ""))
    except InvalidOperation:
        errors["amount"] = "Please enter a valid amount."
        amount = Decimal("0")

    try:
        months = int(months_raw)
    except (ValueError, TypeError):
        errors["months"] = "Please enter a valid repayment period."
        months = 12

    if not errors and product:
        # Validate against product limits
        if amount < product.minimum_amount:
            errors["amount"] = f"Minimum amount is KES {product.minimum_amount:,.0f}."
        elif amount > product.maximum_amount:
            errors["amount"] = f"Maximum amount is KES {product.maximum_amount:,.0f}."

        if months < product.minimum_term:
            errors["months"] = f"Minimum term is {product.minimum_term} months."
        elif months > product.maximum_term:
            errors["months"] = f"Maximum term is {product.maximum_term} months."

    if not errors and product:
        # Calculate fees from product configuration
        total_fees = Decimal("0")
        for fee in product.fees.filter(is_active=True, is_upfront=True):
            if fee.fee_type == "percentage":
                total_fees += amount * (fee.amount / Decimal("100"))
            else:
                total_fees += fee.amount

        result = calculate(
            principal=amount,
            monthly_rate=product.interest_rate,
            num_instalments=months,
            interest_type=product.interest_type,
            fees=total_fees,
        )

        # Snapshot the approved configuration the customer actually saw
        if result.is_valid:
            from .models import CalculationRecord
            record = CalculationRecord.objects.create(
                product=product,
                product_name=product.name,
                interest_type=product.interest_type,
                interest_rate=product.interest_rate,
                principal=amount,
                num_instalments=months,
                total_fees=result.total_fees,
                periodic_instalment=result.periodic_instalment,
                total_interest=result.total_interest,
                total_repayment=result.total_repayment,
            )
            calculation_reference = record.reference
        else:
            calculation_reference = ""

    return render(request, "public/calculators/_result.html", {
        "result": result,
        "product": product,
        "amount": amount,
        "months": months,
        "errors": errors,
        "calculation_reference": calculation_reference,
    })
