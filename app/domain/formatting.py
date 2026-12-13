from __future__ import annotations

import math
from fractions import Fraction

from app.core.exceptions import SolverValidationError
from app.schemas.common import FormattedNumber


def to_fraction(value: float | int | str | Fraction) -> Fraction:
    """Convert numeric input to an exact Fraction, validating finiteness."""
    if isinstance(value, Fraction):
        return value
    if isinstance(value, bool):
        raise SolverValidationError("Ожидалось число, получено логическое значение.")
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise SolverValidationError("Числовое значение должно быть конечным.")
        return Fraction(str(value)).limit_denominator(10**9)
    return Fraction(str(value)).limit_denominator(10**9)


def format_fraction(val: Fraction) -> str:
    """Render Fraction cleanly as integer or 'p/q'."""
    if val.denominator == 1:
        return str(val.numerator)
    return f"{val.numerator}/{val.denominator}"


def fraction_to_latex(val: Fraction) -> str:
    """Render Fraction as LaTeX integer or \\frac{p}{q}."""
    if val.denominator == 1:
        return str(val.numerator)
    if val.numerator < 0:
        return rf"-\frac{{{abs(val.numerator)}}}{{{val.denominator}}}"
    return rf"\frac{{{val.numerator}}}{{{val.denominator}}}"


def make_formatted_number(val: Fraction | float | int) -> FormattedNumber:
    """Build FormattedNumber from Fraction or numeric scalar."""
    frac = to_fraction(val)
    return FormattedNumber(
        exact=format_fraction(frac),
        value=round(float(frac), 6),
        latex=fraction_to_latex(frac),
    )


def format_float_number(val: float, precision: int = 6) -> FormattedNumber:
    """Build FormattedNumber for irrational/long-precision floats."""
    rounded = round(val, precision)
    text = f"{rounded:.{precision}f}".rstrip("0").rstrip(".") or "0"
    return FormattedNumber(exact=text, value=rounded, latex=text)


def format_linear_expr_latex(
    coeffs: list[Fraction],
    var_names: list[str],
) -> str:
    """Format a linear combination c_1 x_1 + c_2 x_2 ... in LaTeX."""
    parts: list[str] = []
    for coeff, name in zip(coeffs, var_names, strict=True):
        if coeff == 0:
            continue
        abs_coeff = abs(coeff)
        coeff_str = "" if abs_coeff == 1 else fraction_to_latex(abs_coeff)
        term = f"{coeff_str}{name}"
        if not parts:
            parts.append(f"-{term}" if coeff < 0 else term)
        else:
            sign = "-" if coeff < 0 else "+"
            parts.append(f" {sign} {term}")
    return "".join(parts) if parts else "0"
