"""LLM invoice extraction with a cost-aware model cascade.

Flow per document:
  1. Cheapest tier reads the invoice into RawInvoice JSON (constrained decoding).
  2. Code validates it (check digit, arithmetic, tax split, rate slab).
  3. If rejected, the next tier gets the same document plus the validation
     errors as feedback. Stop at the first tier whose output is not rejected.
  4. If every tier rejects and two tiers read the same numbers, the document
     itself is wrong (the models agree); otherwise the reading is unreliable.
     Either way it goes to a human, with the reason.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field

from opentelemetry.trace import Status, StatusCode

from .llm import LLMClient
from .schema import KEY_FIELDS, Decision, RawInvoice, ValidationResult, llm_schema, validate_invoice
from .tracing import get_tracer

SYSTEM_PROMPT = """You read Indian GST invoices and return their fields as JSON.
Rules:
- Copy values exactly as printed. Never compute, correct or round a number.
- Amounts are plain numbers: no commas, no currency symbol. "1,18,000.00" -> 118000.00
- vendor_gstin is the SUPPLIER's GSTIN (seller, "from", "billed by"). The buyer's GSTIN goes in buyer_gstin.
- subtotal is the taxable value before GST. total is the grand total payable.
- If CGST and SGST are printed, fill cgst and sgst and leave igst null. If IGST is printed, fill igst only.
- invoice_date in YYYY-MM-DD.
- Use null for anything not printed."""


@dataclass(frozen=True)
class Tier:
    model: str
    usd_per_m_input: float   # price assumption, see README "Cost model"
    usd_per_m_output: float

    def cost(self, input_tokens: int, output_tokens: int) -> float:
        return (input_tokens * self.usd_per_m_input + output_tokens * self.usd_per_m_output) / 1e6


def default_tiers() -> list[Tier]:
    return [
        Tier(os.getenv("REI_SMALL_MODEL", "llama3.2"), 0.02, 0.04),
        Tier(os.getenv("REI_LARGE_MODEL", "phi4"), 0.10, 0.20),
    ]


@dataclass
class Attempt:
    model: str
    decision: Decision
    errors: list[str]
    warnings: list[str]
    invoice: RawInvoice | None
    input_tokens: int
    output_tokens: int
    latency_ms: float
    cost_usd: float


@dataclass
class ExtractionResult:
    decision: Decision
    invoice: RawInvoice | None
    errors: list[str]
    warnings: list[str]
    reason: str
    attempts: list[Attempt] = field(default_factory=list)

    @property
    def escalated(self) -> bool:
        return len(self.attempts) > 1

    @property
    def cost_usd(self) -> float:
        return sum(a.cost_usd for a in self.attempts)

    @property
    def latency_ms(self) -> float:
        return sum(a.latency_ms for a in self.attempts)

    @property
    def final_model(self) -> str:
        return self.attempts[-1].model if self.attempts else ""


# Feedback for the next tier names WHAT failed, never the failed VALUES. An earlier version quoted
# "Arithmetic mismatch: 13500064.45 + ..." and phi4 copied the small model's misread number
# (anchoring), although it reads the same invoice correctly with no feedback.
FEEDBACK_HINTS = [
    ("Arithmetic mismatch", "Subtotal plus taxes did not equal the total. Re-read every amount digit by digit. "
     "Indian grouping: 13,50,006.45 means 1350006.45 (thirteen lakh fifty thousand six)."),
    ("split equally", "CGST and SGST were read as different amounts. Re-read both tax lines."),
    ("both present", "Both IGST and CGST/SGST were filled. Fill only the taxes printed on the invoice."),
    ("check digit", "A GSTIN failed its check digit. Re-read each of its 15 characters."),
    ("does not match the 15-character format", "A GSTIN was not 15 valid characters. Re-read it exactly."),
    ("state code", "A GSTIN had an unknown state code. Re-read its first two digits."),
    ("seller/buyer", "The buyer's GSTIN was used as the supplier's. Take vendor_gstin from the seller."),
    ("vendor_gstin missing", "vendor_gstin was empty. Look for the seller's GSTIN anywhere on the page."),
    ("invoice_number missing", "invoice_number was empty. Look for it; use null only if it is not printed."),
    ("subtotal or total missing", "subtotal or total was empty. Look for taxable value and grand total."),
    ("does not appear in the document", "An identifier was not copied exactly from the page. Copy it "
     "character for character, or use null."),
    ("looks like a label", "A label was copied instead of a value. If no value is printed, use null."),
    ("is a date", "A date was used as the invoice number. If no invoice number is printed, use null."),
    ("YYYY-MM-DD", "invoice_date must be written as YYYY-MM-DD."),
    ("not valid JSON", "The output was not valid JSON."),
]


def feedback_hints(errors: list[str]) -> list[str]:
    hints: list[str] = []
    for error in errors:
        hint = next((h for key, h in FEEDBACK_HINTS if key in error), "A validation check failed. Re-read all fields.")
        if hint not in hints:
            hints.append(hint)
    return hints


def _messages(document: str, feedback: list[str] | None) -> list[dict]:
    msgs = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Invoice:\n<<<\n{document}\n>>>"},
    ]
    if feedback:
        msgs.append({
            "role": "user",
            "content": "A previous reading failed these checks:\n- " + "\n- ".join(feedback_hints(feedback))
            + "\nRead the invoice again carefully. If the printed document really has this problem, "
            "copy the printed values anyway.",
        })
    return msgs


def extract_once(document: str, client: LLMClient, tier: Tier, feedback: list[str] | None = None) -> Attempt:
    tracer = get_tracer()
    with tracer.start_as_current_span("llm.extract") as span:
        span.set_attributes({
            "gen_ai.operation.name": "chat",
            "gen_ai.request.model": tier.model,
            "rei.feedback_errors": len(feedback or []),
        })
        resp = client.chat(tier.model, _messages(document, feedback), schema=llm_schema())
        cost = tier.cost(resp.input_tokens, resp.output_tokens)
        span.set_attributes({
            "gen_ai.usage.input_tokens": resp.input_tokens,
            "gen_ai.usage.output_tokens": resp.output_tokens,
            "rei.cost_usd": cost,
            "rei.llm_latency_ms": resp.latency_ms,
        })
        try:
            raw = RawInvoice.model_validate(json.loads(resp.content))
        except (json.JSONDecodeError, ValueError) as exc:
            span.set_status(Status(StatusCode.ERROR, "unparseable output"))
            span.set_attribute("rei.decision", "rejected")
            return Attempt(tier.model, "rejected", [f"model output is not valid JSON: {exc}"[:200]], [],
                           None, resp.input_tokens, resp.output_tokens, resp.latency_ms, cost)

        with tracer.start_as_current_span("validate") as vspan:
            result: ValidationResult = validate_invoice(raw, document)
            vspan.set_attributes({
                "rei.decision": result.decision,
                "rei.errors": result.errors,
                "rei.warnings": result.warnings,
            })
        span.set_attributes({"rei.decision": result.decision, "rei.output": result.invoice.model_dump_json()})
        return Attempt(tier.model, result.decision, result.errors, result.warnings, result.invoice,
                       resp.input_tokens, resp.output_tokens, resp.latency_ms, cost)


def _same_reading(a: RawInvoice | None, b: RawInvoice | None) -> bool:
    if a is None or b is None:
        return False
    return all(getattr(a, f) == getattr(b, f) for f in KEY_FIELDS)


def extract_invoice(document: str, client: LLMClient, tiers: list[Tier] | None = None) -> ExtractionResult:
    tiers = tiers or default_tiers()
    tracer = get_tracer()
    with tracer.start_as_current_span("extract_invoice") as root:
        root.set_attribute("rei.document_chars", len(document))
        attempts: list[Attempt] = []
        feedback: list[str] | None = None
        for tier in tiers:
            attempt = extract_once(document, client, tier, feedback)
            attempts.append(attempt)
            if attempt.decision != "rejected":
                break
            feedback = attempt.errors

        last = attempts[-1]
        if last.decision != "rejected":
            reason = f"{last.decision} by {last.model}" + (" after escalation" if len(attempts) > 1 else "")
        elif len(attempts) > 1 and _same_reading(attempts[-2].invoice, last.invoice):
            reason = "document error: tiers agree on the values and they fail validation"
        else:
            reason = "unreliable reading: tiers disagree or cannot read the document"

        result = ExtractionResult(last.decision, last.invoice, last.errors, last.warnings, reason, attempts)
        root.set_attributes({
            "rei.decision": result.decision,
            "rei.reason": reason,
            "rei.final_model": result.final_model,
            "rei.escalated": result.escalated,
            "rei.cost_usd": result.cost_usd,
        })
        return result
