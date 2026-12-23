"""Tools the agents may use. Code does all the arithmetic, never the model."""

import re
from collections.abc import Callable
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from pydantic import BaseModel, Field

CHARSET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
GSTIN_FORMAT = re.compile(r"^\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")


def check_digit(first14: str) -> str:
    total = 0
    for i, ch in enumerate(first14):
        product = CHARSET.index(ch) * (2 if i % 2 else 1)
        total += product // 36 + product % 36
    return CHARSET[(36 - total % 36) % 36]


class GstArgs(BaseModel):
    supplier_gstin: str
    buyer_state_code: str = Field(pattern=r"^\d{2}$")
    taxable_value: Decimal = Field(gt=0)
    rate_percent: Decimal = Field(ge=0, le=100)


class Line(BaseModel):
    label: str
    actual: Decimal
    budget: Decimal = Field(gt=0)


class Lines(BaseModel):
    lines: list[Line] = Field(min_length=1)


def money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), ROUND_HALF_UP)


def gst_tax(args: GstArgs) -> str:
    gstin = args.supplier_gstin.upper()
    if not GSTIN_FORMAT.match(gstin) or check_digit(gstin[:14]) != gstin[14]:
        raise ValueError(f"GSTIN {gstin} is not valid")
    tax = money(args.taxable_value * args.rate_percent / 100)
    total = money(args.taxable_value + tax)
    if gstin[:2] == args.buyer_state_code:
        half = money(tax / 2)
        return f"Sale within state {gstin[:2]}. CGST {half}, SGST {half}. Total {total}."
    return f"Sale between states {gstin[:2]} and {args.buyer_state_code}. IGST {tax}. Total {total}."


def _variance(line: Line) -> Decimal:
    return money((line.actual - line.budget) / line.budget * 100)


def performance(args: Lines) -> str:
    return "; ".join(f"{x.label}: {_variance(x)}% against budget" for x in args.lines)


def narrate(args: Lines) -> str:
    sentences = []
    for x in args.lines:
        word = "above" if x.actual > x.budget else "below" if x.actual < x.budget else "on"
        sentences.append(f"{x.label} was {x.actual}, {abs(_variance(x))}% {word} the budget of {x.budget}.")
    return " ".join(sentences)


def summarize(args: Lines) -> str:
    worst = min(args.lines, key=_variance)
    best = max(args.lines, key=_variance)
    return (f"{len(args.lines)} lines reviewed. Best: {best.label} ({_variance(best)}%). "
            f"Weakest: {worst.label} ({_variance(worst)}%).")


@dataclass(frozen=True)
class Tool:
    description: str
    args: type[BaseModel]
    run: Callable[..., str]


LINES_HELP = 'args: {"lines": [{"label": text, "actual": number, "budget": number}]}'
TOOLS: dict[str, Tool] = {
    "gst_tax": Tool(
        "Indian indirect tax (GST) on one sale. args: supplier_gstin, buyer_state_code "
        "(2 digits), taxable_value, rate_percent", GstArgs, gst_tax),
    "performance": Tool(f"Variance of actual against budget. {LINES_HELP}", Lines, performance),
    "narrate": Tool(f"Sentences explaining business figures. {LINES_HELP}", Lines, narrate),
    "summarize": Tool(f"Short summary: best and weakest line. {LINES_HELP}", Lines, summarize),
}
