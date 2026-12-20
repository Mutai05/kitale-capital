"""
calculators/services.py

Backend loan calculation engine.
All monetary arithmetic uses Python Decimal — no floats.

The browser never supplies interest rates, fees, or calculation methods.
Every value comes from the approved product configuration retrieved from the database.
"""

from decimal import Decimal, ROUND_HALF_UP
from dataclasses import dataclass, field
from typing import Optional


ZERO = Decimal("0")
ONE = Decimal("1")
HUNDRED = Decimal("100")


@dataclass
class CalculationInput:
    principal: Decimal
    monthly_rate: Decimal          # As a percentage, e.g. 2.5 for 2.5%
    num_instalments: int
    interest_type: str             # matches Product.InterestType choices
    fees: Decimal = ZERO           # Fees included in instalments
    upfront_fees: Decimal = ZERO
    insurance: Decimal = ZERO      # Monthly or upfront


@dataclass
class InstalmentsRow:
    period: int
    opening_balance: Decimal
    principal_payment: Decimal
    interest_payment: Decimal
    fee_payment: Decimal
    total_payment: Decimal
    closing_balance: Decimal


@dataclass
class CalculationResult:
    principal: Decimal
    monthly_rate: Decimal
    num_instalments: int
    interest_type: str
    total_interest: Decimal
    total_fees: Decimal
    total_repayment: Decimal
    periodic_instalment: Decimal
    upfront_fees: Decimal = ZERO
    schedule: list = field(default_factory=list)
    error: Optional[str] = None

    @property
    def is_valid(self):
        return self.error is None

    @property
    def final_instalment(self):
        return self.schedule[-1].total_payment if self.schedule else self.periodic_instalment


def _round(value: Decimal) -> Decimal:
    """Round to 2 decimal places using banker's rounding."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_flat_rate(inp: CalculationInput) -> CalculationResult:
    """
    Flat-rate interest calculation.

    I = P × r × t
    M = (P + I + instalment fees) / n
    Total cost adds upfront fees separately.
    """
    r = inp.monthly_rate / HUNDRED
    total_interest = _round(inp.principal * r * inp.num_instalments)
    upfront_fees = _round(inp.upfront_fees)
    total_fees = _round(inp.fees + upfront_fees)
    scheduled_repayment = _round(inp.principal + total_interest + inp.fees)
    total_repayment = _round(scheduled_repayment + upfront_fees)
    periodic_instalment = _round(scheduled_repayment / inp.num_instalments)

    # Build schedule
    schedule = []
    balance = inp.principal
    for i in range(1, inp.num_instalments + 1):
        interest_pmt = _round(inp.principal * r)
        principal_pmt = _round(inp.principal / inp.num_instalments)
        fee_pmt = _round(inp.fees / inp.num_instalments)
        total_pmt = principal_pmt + interest_pmt + fee_pmt
        balance -= principal_pmt
        schedule.append(InstalmentsRow(
            period=i,
            opening_balance=_round(balance + principal_pmt),
            principal_payment=principal_pmt,
            interest_payment=interest_pmt,
            fee_payment=fee_pmt,
            total_payment=total_pmt,
            closing_balance=_round(max(balance, ZERO)),
        ))

    return CalculationResult(
        principal=inp.principal,
        monthly_rate=inp.monthly_rate,
        num_instalments=inp.num_instalments,
        interest_type=inp.interest_type,
        total_interest=total_interest,
        total_fees=total_fees,
        total_repayment=total_repayment,
        periodic_instalment=periodic_instalment,
        upfront_fees=upfront_fees,
        schedule=schedule,
    )


def calculate_reducing_balance(inp: CalculationInput) -> CalculationResult:
    """
    Reducing-balance (amortising) calculation.

    M = P × [i(1+i)^n] / [(1+i)^n − 1]
    """
    i = inp.monthly_rate / HUNDRED
    n = inp.num_instalments
    P = inp.principal

    if i == ZERO:
        # Zero interest edge case
        base_instalment = _round(P / n)
        total_interest = ZERO
    else:
        factor = (ONE + i) ** n
        base_instalment = _round(P * (i * factor) / (factor - ONE))
        total_interest = _round(base_instalment * n - P)

    upfront_fees = _round(inp.upfront_fees)
    total_fees = _round(inp.fees + upfront_fees)
    total_repayment = _round(P + total_interest + total_fees)
    periodic_instalment = _round(base_instalment + inp.fees / n)

    # Build schedule
    schedule = []
    balance = P
    for period in range(1, n + 1):
        interest_pmt = _round(balance * i)
        principal_pmt = base_instalment - interest_pmt
        fee_pmt = _round(inp.fees / n)
        balance = _round(balance - principal_pmt)
        schedule.append(InstalmentsRow(
            period=period,
            opening_balance=_round(balance + principal_pmt),
            principal_payment=principal_pmt,
            interest_payment=interest_pmt,
            fee_payment=fee_pmt,
            total_payment=base_instalment + fee_pmt,
            closing_balance=_round(max(balance, ZERO)),
        ))

    return CalculationResult(
        principal=P,
        monthly_rate=inp.monthly_rate,
        num_instalments=n,
        interest_type=inp.interest_type,
        total_interest=total_interest,
        total_fees=total_fees,
        total_repayment=total_repayment,
        periodic_instalment=periodic_instalment,
        upfront_fees=upfront_fees,
        schedule=schedule,
    )


def calculate_interest_only(inp: CalculationInput) -> CalculationResult:
    """Interest-only calculation: interest and fees are paid periodically,
    with the principal repaid in full on the final instalment."""
    r = inp.monthly_rate / HUNDRED
    monthly_interest = _round(inp.principal * r)
    fee_payment = _round(inp.fees / inp.num_instalments)
    monthly_payment = _round(monthly_interest + fee_payment)
    total_interest = _round(monthly_interest * inp.num_instalments)
    upfront_fees = _round(inp.upfront_fees)
    total_fees = _round(inp.fees + upfront_fees)
    total_repayment = _round(inp.principal + total_interest + total_fees)

    schedule = []
    balance = inp.principal
    for period in range(1, inp.num_instalments + 1):
        is_final = period == inp.num_instalments
        principal_payment = inp.principal if is_final else ZERO
        principal_payment = _round(principal_payment)
        fee_pmt = fee_payment
        if is_final:
            fee_pmt = inp.fees - (fee_payment * (inp.num_instalments - 1))
            fee_pmt = _round(fee_pmt)
        balance = _round(balance - principal_payment)
        schedule.append(InstalmentsRow(
            period=period,
            opening_balance=_round(balance + principal_payment),
            principal_payment=principal_payment,
            interest_payment=monthly_interest,
            fee_payment=fee_pmt,
            total_payment=_round(monthly_interest + principal_payment + fee_pmt),
            closing_balance=_round(max(balance, ZERO)),
        ))

    return CalculationResult(
        principal=inp.principal,
        monthly_rate=inp.monthly_rate,
        num_instalments=inp.num_instalments,
        interest_type=inp.interest_type,
        total_interest=total_interest,
        total_fees=total_fees,
        total_repayment=total_repayment,
        periodic_instalment=monthly_payment,
        upfront_fees=upfront_fees,
        schedule=schedule,
    )


def calculate_bullet(inp: CalculationInput) -> CalculationResult:
    """Bullet calculation: only periodic interest and fees are paid until the
    principal is repaid in full in the final period."""
    return calculate_interest_only(inp)


def calculate(
    principal: Decimal,
    monthly_rate: Decimal,
    num_instalments: int,
    interest_type: str,
    fees: Decimal = ZERO,
    upfront_fees: Decimal = ZERO,
) -> CalculationResult:
    """
    Main entry point for the calculator service.

    Validates inputs then dispatches to the correct calculation method.
    Rates and fees must come from the product configuration retrieved from
    the database — never from client-submitted values.
    """
    # Validate
    if principal <= ZERO:
        return CalculationResult(
            principal=principal, monthly_rate=monthly_rate, num_instalments=num_instalments,
            interest_type=interest_type, total_interest=ZERO, total_fees=ZERO,
            total_repayment=ZERO, periodic_instalment=ZERO,
            error="Principal must be greater than zero.",
        )
    if num_instalments < 1:
        return CalculationResult(
            principal=principal, monthly_rate=monthly_rate, num_instalments=num_instalments,
            interest_type=interest_type, total_interest=ZERO, total_fees=ZERO,
            total_repayment=ZERO, periodic_instalment=ZERO,
            error="Number of instalments must be at least 1.",
        )
    if monthly_rate < ZERO:
        return CalculationResult(
            principal=principal, monthly_rate=monthly_rate, num_instalments=num_instalments,
            interest_type=interest_type, total_interest=ZERO, total_fees=ZERO,
            total_repayment=ZERO, periodic_instalment=ZERO,
            error="Interest rate cannot be negative.",
        )
    if fees < ZERO or upfront_fees < ZERO:
        return CalculationResult(
            principal=principal, monthly_rate=monthly_rate, num_instalments=num_instalments,
            interest_type=interest_type, total_interest=ZERO, total_fees=ZERO,
            total_repayment=ZERO, periodic_instalment=ZERO,
            error="Fees cannot be negative.",
        )

    inp = CalculationInput(
        principal=principal,
        monthly_rate=monthly_rate,
        num_instalments=num_instalments,
        interest_type=interest_type,
        fees=fees,
        upfront_fees=upfront_fees,
    )

    if interest_type == "flat":
        return calculate_flat_rate(inp)
    elif interest_type in ("reducing", "fixed_instalment"):
        return calculate_reducing_balance(inp)
    elif interest_type == "interest_only":
        return calculate_interest_only(inp)
    elif interest_type == "bullet":
        return calculate_bullet(inp)
    else:
        # Default to flat rate for unrecognised types
        return calculate_flat_rate(inp)
