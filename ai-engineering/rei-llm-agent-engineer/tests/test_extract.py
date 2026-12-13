"""Cascade routing, cost accounting and tracing, with a scripted LLM."""

from conftest import DOC_TEXT, GOOD, per_model, reply
from rei_agent.extract import Tier, extract_invoice, feedback_hints
from rei_agent.llm import ScriptedClient

SMALL, LARGE = Tier("small", 0.02, 0.04), Tier("large", 0.10, 0.20)
TIERS = [SMALL, LARGE]
DOC = DOC_TEXT


def test_small_model_success_does_not_escalate():
    client = per_model(small=GOOD, large=GOOD)
    r = extract_invoice(DOC, client, TIERS)
    assert r.decision == "accepted" and not r.escalated
    assert [c["model"] for c in client.calls] == ["small"]
    assert r.cost_usd == SMALL.cost(300, 80)


def test_escalates_with_validation_errors_as_feedback():
    client = per_model(small={**GOOD, "total": 99.0}, large=GOOD)
    r = extract_invoice(DOC, client, TIERS)
    assert r.decision == "accepted" and r.escalated and r.final_model == "large"
    feedback = client.calls[1]["messages"][-1]["content"]
    assert "did not equal the total" in feedback
    assert "after escalation" in r.reason


def test_invalid_json_escalates():
    client = per_model(small="not json {", large=GOOD)
    r = extract_invoice(DOC, client, TIERS)
    assert r.decision == "accepted" and r.attempts[0].errors[0].startswith("model output is not valid JSON")


def test_tiers_agree_on_bad_numbers_means_document_error():
    bad = {**GOOD, "total": 12800.0}
    r = extract_invoice(DOC, per_model(small=bad, large=bad), TIERS)
    assert r.decision == "rejected" and r.reason.startswith("document error")


def test_tiers_disagree_means_unreliable_reading():
    r = extract_invoice(DOC, per_model(small={**GOOD, "total": 1.0}, large={**GOOD, "total": 2.0}), TIERS)
    assert r.decision == "rejected" and r.reason.startswith("unreliable reading")


def test_structured_output_schema_is_sent():
    seen = {}

    class Spy(ScriptedClient):
        def chat(self, model, messages, *, schema=None, tools=None, temperature=0.0):
            seen["schema"] = schema
            return reply(GOOD)

    extract_invoice(DOC, Spy(lambda *a: None), TIERS)
    assert "vendor_gstin" in seen["schema"]["properties"]


def test_trace_records_why(spans):
    extract_invoice(DOC, per_model(small={**GOOD, "total": 99.0}, large=GOOD), TIERS)
    finished = {s.name: s for s in spans.get_finished_spans()}
    llm_spans = [s for s in spans.get_finished_spans() if s.name == "llm.extract"]
    assert [s.attributes["gen_ai.request.model"] for s in llm_spans] == ["small", "large"]
    assert llm_spans[0].attributes["rei.decision"] == "rejected"
    assert llm_spans[0].attributes["gen_ai.usage.input_tokens"] == 300
    root = finished["extract_invoice"]
    assert root.attributes["rei.escalated"] is True
    assert root.attributes["rei.final_model"] == "large"
    # every span belongs to the same trace
    assert len({s.context.trace_id for s in spans.get_finished_spans()}) == 1


def test_feedback_never_leaks_the_wrong_values():
    """Anchoring bug: quoting the misread number made the large model copy it."""
    client = per_model(small={**GOOD, "subtotal": 13500064.45, "total": 99.0}, large=GOOD)
    extract_invoice(DOC, client, TIERS)
    feedback = client.calls[1]["messages"][-1]["content"]
    for leaked in ("13500064.45", "99.0", "11800"):
        assert leaked not in feedback


def test_every_validation_error_has_a_specific_hint():
    errors = ["Arithmetic mismatch: 1 + 2 != 4", "CGST 1 != SGST 2: intra-state tax must split equally",
              "GSTIN 'X' fails the check digit (expected N)",
              "invoice_number '17/01/2026' is a date, not an invoice number",
              "vendor_gstin 'X' does not appear in the document (invented?)"]
    hints = feedback_hints(errors)
    assert len(hints) == len(errors) and not any("A validation check failed" in h for h in hints)
