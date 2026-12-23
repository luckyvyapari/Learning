"""Skill extraction with a checked output. `model` stands in for an LLM call."""

import json
import re

ALIASES = {"python3": "python", "fast api": "fastapi", "lang graph": "langgraph"}


def model(text):
    return json.dumps({"skills": ["Python3", "Fast API", "python", "Kubernetes"]})


def extract(text, llm=model):
    found = json.loads(llm(text))["skills"]
    normal = [ALIASES.get(s.lower(), s.lower()) for s in found]
    plain = re.sub(r"\s+", " ", text.lower())
    spelled = {v: k for k, v in ALIASES.items()}
    # keep only skills that are really in the text
    return sorted({s for s in normal if s in plain or spelled.get(s, s) in plain})


print(extract("Need Python3 and Fast API experience."))
