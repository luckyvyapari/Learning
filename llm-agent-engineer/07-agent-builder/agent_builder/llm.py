"""Planner and builder that use a local Ollama model."""

import json
import os
import urllib.request
from typing import Any

from .agent import AgentSpec
from .tools import TOOLS

MODEL = os.getenv("AGENT_MODEL", "llama3.2")
URL = os.getenv("OLLAMA_URL", "http://localhost:11434") + "/api/chat"


def ask_json(system: str, user: str) -> dict[str, Any]:
    body = {"model": MODEL, "stream": False, "format": "json", "options": {"temperature": 0},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    request = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=180) as response:
        return dict(json.loads(json.load(response)["message"]["content"]))


class OllamaPlanner:
    def next_action(self, spec: AgentSpec, task: str, history: list[dict[str, Any]]) -> dict[str, Any]:
        tools = "\n".join(f"- {n}: {TOOLS[n].description}" for n in spec.tools)
        system = (f"{spec.instructions}\nTools:\n{tools}\n"
                  'Reply with JSON only: {"tool": "<name>", "args": {...}} to call a tool, '
                  'or {"done": true} when the history already answers the task. '
                  "Copy numbers exactly from the task. Never calculate.")
        return ask_json(system, json.dumps({"task": task, "history": history}))


def build_with_llm(prompt: str) -> AgentSpec:
    """Prompt to agent: the model proposes, Pydantic decides if it is allowed."""
    tools = "\n".join(f"- {n}: {t.description}" for n, t in TOOLS.items())
    system = ("You design an agent from a user's request. Pick only the tools it needs.\n"
              f"Tools:\n{tools}\n"
              'Reply with JSON only: {"name": "...", "instructions": "...", "tools": ["..."]}')
    return AgentSpec.model_validate(ask_json(system, prompt))
