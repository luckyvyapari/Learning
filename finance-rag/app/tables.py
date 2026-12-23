"""Turn table rows into labelled facts, so the model never has to count columns.

"Defence 450733 491732 567855 594585" becomes
"Defence: 2024-25 Actuals 450733; 2025-26 Budget Estimates 491732; ..."
"""

import re

YEAR = re.compile(r"\b(20\d\d)-(?:20)?(\d\d)\b")
KIND = re.compile(r"\b(Actuals|Budget|BE|Revised|RE)\b")
NAMES = {"Actuals": "Actuals", "Budget": "Budget Estimates", "BE": "Budget Estimates",
         "Revised": "Revised Estimates", "RE": "Revised Estimates"}
NUMBER = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def columns(rows: list[str]) -> list[str]:
    """Column labels from a header of years and Actuals/BE/RE. Empty when the header is unclear."""
    years: list[str] = []
    kinds: list[str] = []
    for row in rows[:16]:
        found_years = [f"{a}-{b}" for a, b in YEAR.findall(row)]
        found_kinds = KIND.findall(row)
        if len(found_years) >= 3 and not years:
            years = found_years
        if len(found_kinds) >= 3 and not kinds:
            kinds = [NAMES[k] for k in found_kinds]
    if not years or len(kinds) != len(years):
        return []
    return [f"{year} {kind}" for year, kind in zip(years, kinds)]


def facts(rows: list[str]) -> list[str]:
    labels = columns(rows)
    if not labels:
        return []
    found, previous = [], ""
    for row in rows:
        parts = row.split()
        values: list[str] = []
        while parts and NUMBER.fullmatch(parts[-1]) and len(values) < len(labels):
            values.insert(0, parts.pop())
        # Drop the leading row number ("17.") from the name.
        name = re.sub(r"^(?:\d+\.?\s+|[IVX]+\s+|[a-z]\.\s+)+", "", " ".join(parts)).strip(" .")
        name = re.sub(r"\s+\d+\.?\s+", " ", name)
        if len(values) == len(labels) and not YEAR.search(row):
            label = name if re.search(r"[A-Za-z]{3}", name) else previous
            if re.search(r"[A-Za-z]{3}", label):
                found.append(f"{label}: " + "; ".join(f"{c} {v}" for c, v in zip(labels, values)))
        previous = name
    return found
