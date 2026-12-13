"""LLM clients: Ollama (dev), any OpenAI-compatible server (vLLM in prod), and a scripted fake for tests."""

from __future__ import annotations

import json
import os
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

import httpx


@dataclass
class LLMResponse:
    content: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: float = 0.0
    tool_calls: list[dict[str, Any]] = field(default_factory=list)


class LLMClient(Protocol):
    def chat(
        self,
        model: str,
        messages: list[dict[str, Any]],
        *,
        schema: dict | None = None,
        tools: list[dict] | None = None,
        temperature: float = 0.0,
    ) -> LLMResponse: ...


class OllamaClient:
    """Calls Ollama's /api/chat. `schema` uses Ollama structured outputs (constrained decoding)."""

    def __init__(self, base_url: str | None = None, timeout: float = 180.0):
        self.base_url = (base_url or os.getenv("OLLAMA_URL") or "http://localhost:11434").rstrip("/")
        self._http = httpx.Client(timeout=timeout)

    def chat(self, model, messages, *, schema=None, tools=None, temperature=0.0) -> LLMResponse:
        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature},
        }
        if schema:
            payload["format"] = schema
        if tools:
            payload["tools"] = tools
        start = time.perf_counter()
        resp = self._http.post(f"{self.base_url}/api/chat", json=payload)
        resp.raise_for_status()
        data = resp.json()
        msg = data.get("message", {})
        calls = [
            {"name": c["function"]["name"], "arguments": c["function"].get("arguments") or {}}
            for c in msg.get("tool_calls") or []
        ]
        return LLMResponse(
            content=msg.get("content", ""),
            model=model,
            input_tokens=data.get("prompt_eval_count", 0),
            output_tokens=data.get("eval_count", 0),
            latency_ms=round((time.perf_counter() - start) * 1000, 1),
            tool_calls=calls,
        )


class OpenAICompatClient:
    """Calls /v1/chat/completions. Works with vLLM (`vllm serve <model>`), LM Studio, hosted APIs."""

    def __init__(self, base_url: str | None = None, api_key: str | None = None, timeout: float = 180.0):
        self.base_url = (base_url or os.getenv("OPENAI_BASE_URL") or "http://localhost:8000/v1").rstrip("/")
        headers = {"Authorization": f"Bearer {api_key or os.getenv('OPENAI_API_KEY', 'EMPTY')}"}
        self._http = httpx.Client(timeout=timeout, headers=headers)

    def chat(self, model, messages, *, schema=None, tools=None, temperature=0.0) -> LLMResponse:
        payload: dict[str, Any] = {"model": model, "messages": messages, "temperature": temperature}
        if schema:
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "output", "schema": schema},
            }
        if tools:
            payload["tools"] = tools
        start = time.perf_counter()
        resp = self._http.post(f"{self.base_url}/chat/completions", json=payload)
        resp.raise_for_status()
        data = resp.json()
        msg = data["choices"][0]["message"]
        calls = [
            {"name": c["function"]["name"], "arguments": json.loads(c["function"]["arguments"] or "{}")}
            for c in msg.get("tool_calls") or []
        ]
        usage = data.get("usage", {})
        return LLMResponse(
            content=msg.get("content") or "",
            model=model,
            input_tokens=usage.get("prompt_tokens", 0),
            output_tokens=usage.get("completion_tokens", 0),
            latency_ms=round((time.perf_counter() - start) * 1000, 1),
            tool_calls=calls,
        )


class ScriptedClient:
    """Test double: `handler(model, messages, tools)` returns the LLMResponse to send back."""

    def __init__(self, handler: Callable[[str, list[dict], list[dict] | None], LLMResponse]):
        self.handler = handler
        self.calls: list[dict[str, Any]] = []

    def chat(self, model, messages, *, schema=None, tools=None, temperature=0.0) -> LLMResponse:
        self.calls.append({"model": model, "messages": messages, "tools": tools})
        return self.handler(model, messages, tools)


def default_client() -> LLMClient:
    if os.getenv("REI_LLM_BACKEND", "ollama") == "openai":
        return OpenAICompatClient()
    return OllamaClient()
