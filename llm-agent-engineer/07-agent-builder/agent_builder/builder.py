"""Offline prompt-to-agent builder using keywords. Needs no model."""

from .agent import AgentSpec

KEYWORDS = {
    "gst_tax": ("gst", "tax", "invoice"),
    "performance": ("performance", "variance", "budget"),
    "narrate": ("narration", "narrate", "explain"),
    "summarize": ("summary", "summarise", "summarize"),
}


def build_agent(prompt: str) -> AgentSpec:
    text = prompt.lower()
    tools = [name for name, words in KEYWORDS.items() if any(w in text for w in words)]
    if not tools:
        raise ValueError("No matching tool. Mention tax, performance, narration or summary.")
    return AgentSpec(name=f"{tools[0]}-agent", instructions=prompt.strip(), tools=tools)
