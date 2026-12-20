"""calculators/views.py — HTMX-powered loan calculator."""

from decimal import Decimal, InvalidOperation
from django.shortcuts import render
from django.views.generic import TemplateView
from django.http import HttpResponse

from apps.products.models import Product
from .services import calculate


def _calculator_products():
    return Product.objects.filter(
        status=Product.Status.PUBLISHED,
        calculator_enabled=True,
        term_unit=Product.TermUnit.MONTHS,
    ).order_by("display_order", "name")


class CalculatorPageView(TemplateView):
    template_name = "public/calculators/calculator.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["products"] = _calculator_products()
        ctx["selected_product_id"] = self.request.GET.get("product", "")
        return ctx


def calculator_estimate(request):
    """
    Estimate endpoint: POST /loan-calculator/estimate/

    Receives product_id, amount, and months.
    Retrieves product config from the database.
    Returns a partial to HTMX and a full calculator page for standard POSTs.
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
        product = Product.objects.get(
            pk=product_id,
            status=Product.Status.PUBLISHED,
            calculator_enabled=True,
        )
    except Product.DoesNotExist:
        errors["product"] = "Please select a valid product."
    except (TypeError, ValueError):
        errors["product"] = "Please select a valid product."

    try:
        amount = Decimal(amount_raw.replace(",", ""))
        if not amount.is_finite():
            raise InvalidOperation
    except InvalidOperation:
        errors["amount"] = "Please enter a valid amount."
        amount = Decimal("0")

    try:
        months = int(months_raw)
    except (ValueError, TypeError):
        errors["months"] = "Please enter a valid repayment period."
        months = 12

    if product and product.term_unit != Product.TermUnit.MONTHS:
        errors["product"] = (
            "Online repayment estimates are currently available for monthly "
            "products only. Contact us for a quotation."
        )

    if not errors and product:
        # Validate against product limits
        if amount < product.minimum_amount:
            errors["amount"] = f"Minimum amount is KES {product.minimum_amount:,.2f}."
        elif amount > product.maximum_amount:
            errors["amount"] = f"Maximum amount is KES {product.maximum_amount:,.2f}."

        if months < product.minimum_term:
            errors["months"] = f"Minimum term is {product.minimum_term} months."
        elif months > product.maximum_term:
            errors["months"] = f"Maximum term is {product.maximum_term} months."

    if not errors and product:
        # Calculate fees from product configuration
        instalment_fees = Decimal("0")
        upfront_fees = Decimal("0")
        for fee in product.fees.filter(is_active=True):
            if fee.fee_type == "percentage":
                fee_amount = amount * (fee.amount / Decimal("100"))
            else:
                fee_amount = fee.amount
            if fee.is_upfront:
                upfront_fees += fee_amount
            else:
                instalment_fees += fee_amount

        result = calculate(
            principal=amount,
            monthly_rate=product.interest_rate,
            num_instalments=months,
            interest_type=product.interest_type,
            fees=instalment_fees,
            upfront_fees=upfront_fees,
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
                upfront_fees=result.upfront_fees,
                periodic_instalment=result.periodic_instalment,
                total_interest=result.total_interest,
                total_repayment=result.total_repayment,
            )
            calculation_reference = record.reference
        else:
            calculation_reference = ""

    context = {
        "result": result,
        "product": product,
        "amount": amount,
        "months": months,
        "amount_input": amount_raw,
        "months_input": months_raw,
        "errors": errors,
        "calculation_reference": calculation_reference,
    }

    if request.headers.get("HX-Request") == "true":
        return render(request, "public/calculators/_result.html", context)

    context.update({
        "products": _calculator_products(),
        "selected_product_id": product_id or "",
    })
    return render(request, "public/calculators/calculator.html", context)
