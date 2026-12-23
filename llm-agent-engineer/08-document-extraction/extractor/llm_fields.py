"""Real layouts defeat fixed labels. Let a local model pick the fields, then let code check them.

The model may only copy text. A value that is not in the OCR text, or a GSTIN with a wrong
check digit, is dropped and reported.
"""

import json
import re
import urllib.request

from extractor.invoice import check_digit

URL = "http://localhost:11434/api/chat"
GSTIN = re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b")
PROMPT = """This is OCR text of an Indian tax invoice. Copy these values exactly as written.
Reply with JSON: {"invoice_number": "", "invoice_date": "", "total_payable": ""}
invoice_number: the bill or invoice number, not an order, acknowledgement or phone number.
invoice_date: the date of the invoice.
total_payable: the final amount to pay including tax and round off.
Use "" when the text does not show the value."""


def ask(text: str, model: str) -> dict:
    body = {"model": model, "stream": False, "format": "json", "options": {"temperature": 0, "num_ctx": 8192},
            "messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": text}]}
    request = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        reply = json.loads(json.load(response)["message"]["content"])
    return reply if isinstance(reply, dict) else {}


def valid_gstins(text: str) -> list[str]:
    """No model needed: the pattern and check digit identify a GSTIN. Order of first appearance."""
    found = [g for g in GSTIN.findall(text) if check_digit(g[:14]) == g[14]]
    return list(dict.fromkeys(found))


def in_text(value: str, text: str) -> bool:
    squash = lambda s: re.sub(r"[\s,₹]+", "", s).upper()  # noqa: E731
    return bool(value) and squash(value) in squash(text)


def extract(text: str, model: str = "llama3.2") -> dict:
    reply = ask(text, model)
    fields: dict = {"gstins": valid_gstins(text), "dropped": []}
    for name in ("invoice_number", "invoice_date", "total_payable"):
        value = str(reply.get(name, "")).strip()
        fields[name] = value if in_text(value, text) else None
        if value and fields[name] is None:
            fields["dropped"].append(f"{name}: {value!r} is not in the document text")
    return fields
