"""GSTIN validation: format, state code and the mod-36 check digit.

A regex alone accepts GSTINs with a wrong last character. OCR and LLMs both
produce such near-misses (O vs 0, 8 vs B), so we verify the check digit in code.
"""

from __future__ import annotations

import re

CHARSET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
GSTIN_FORMAT = re.compile(r"^\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")

STATE_CODES = {
    "01": "Jammu and Kashmir", "02": "Himachal Pradesh", "03": "Punjab", "04": "Chandigarh",
    "05": "Uttarakhand", "06": "Haryana", "07": "Delhi", "08": "Rajasthan", "09": "Uttar Pradesh",
    "10": "Bihar", "11": "Sikkim", "12": "Arunachal Pradesh", "13": "Nagaland", "14": "Manipur",
    "15": "Mizoram", "16": "Tripura", "17": "Meghalaya", "18": "Assam", "19": "West Bengal",
    "20": "Jharkhand", "21": "Odisha", "22": "Chhattisgarh", "23": "Madhya Pradesh",
    "24": "Gujarat", "26": "Dadra and Nagar Haveli and Daman and Diu", "27": "Maharashtra",
    "29": "Karnataka", "30": "Goa", "31": "Lakshadweep", "32": "Kerala", "33": "Tamil Nadu",
    "34": "Puducherry", "35": "Andaman and Nicobar Islands", "36": "Telangana",
    "37": "Andhra Pradesh", "38": "Ladakh",
}


def check_digit(first14: str) -> str:
    """Compute the 15th character of a GSTIN from its first 14."""
    total = 0
    for i, ch in enumerate(first14):
        product = CHARSET.index(ch) * (2 if i % 2 else 1)
        total += product // 36 + product % 36
    return CHARSET[(36 - total % 36) % 36]


def validate_gstin(gstin: str) -> list[str]:
    """Return a list of problems; an empty list means the GSTIN is valid."""
    gstin = (gstin or "").strip().upper()
    if not GSTIN_FORMAT.match(gstin):
        return [f"GSTIN '{gstin}' does not match the 15-character format"]
    problems = []
    if gstin[:2] not in STATE_CODES:
        problems.append(f"GSTIN '{gstin}' has unknown state code {gstin[:2]}")
    if check_digit(gstin[:14]) != gstin[14]:
        problems.append(f"GSTIN '{gstin}' fails the check digit (expected {check_digit(gstin[:14])})")
    return problems


def make_gstin(state: str, pan: str, entity: str = "1") -> str:
    """Build a valid GSTIN from a state code and PAN (used by the synthetic data generator)."""
    first14 = f"{state}{pan}{entity}Z"
    return first14 + check_digit(first14)
