"""Question flow in LangGraph: retrieve, answer, check, and refuse when the check fails."""

import json
import re
from typing import Any, TypedDict

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph

from app.retrieve import Chunk, Index

REFUSAL = "I could not find this in the documents."
PROMPT = """You answer questions about finance documents.
Use only the numbered sources. Some sources give one table row with each value labelled by year and type:
prefer those, pick the row whose name matches the question, then the year and type asked for.
Reply with JSON: {"found": true, "answer": "<one short sentence with the value and unit>", "source": <number of the source used>}
If the sources do not contain the answer, reply {"found": false}. Never calculate or guess a number."""


class State(TypedDict, total=False):
    question: str
    k: int
    chunks: list[Chunk]
    reply: dict[str, Any]
    answer: str
    status: str
    reason: str
    citation: dict[str, Any] | None
    steps: list[str]


def numbers(text: str) -> set[str]:
    """Every number without grouping commas, so 16,95,768 matches 1695768."""
    return {n.replace(",", "").rstrip(".") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", text)}


def build_graph(index: Index, model: BaseChatModel):
    def retrieve(state: State) -> State:
        chunks = index.search(state["question"], state.get("k", 5))
        pages = ", ".join(f"{c.doc} p{c.page}" for c in chunks)
        return {"chunks": chunks, "steps": [*state.get("steps", []), f"retrieved {len(chunks)} chunks: {pages}"]}

    def answer(state: State) -> State:
        sources = "\n\n".join(f"SOURCE {n}\n{c.text}" for n, c in enumerate(state["chunks"], start=1))
        message = model.invoke([SystemMessage(PROMPT), HumanMessage(f"{sources}\n\nQuestion: {state['question']}")])
        try:
            reply = json.loads(str(message.content))
        except json.JSONDecodeError:
            reply = {}
        reply = reply if isinstance(reply, dict) else {}
        return {"reply": reply, "steps": [*state["steps"], f"model replied: {str(message.content)[:200]}"]}

    def check(state: State) -> State:
        """Code decides. Each number in the answer must be in a retrieved source or in the question."""
        reply, chunks = state["reply"], state["chunks"]
        value = reply.get("answer", "")
        text = " ".join(map(str, value.values())) if isinstance(value, dict) else str(value).strip()
        if reply.get("found") is not True or not text:
            return {"status": "not_found", "reason": "the model found no answer"}
        claimed = numbers(text) - numbers(state["question"])
        order = list(range(len(chunks)))
        source = reply.get("source")
        if isinstance(source, int) and 1 <= source <= len(chunks):
            order.remove(source - 1)
            order.insert(0, source - 1)
        asked = set(re.findall(r"20\d\d-\d\d", state["question"]))
        columns = [pair for c in chunks
                   for pair in re.findall(r"(20\d\d-\d\d) [A-Za-z ]+? (-?\d[\d,]*(?:\.\d+)?)", c.text)]
        for n in claimed:
            years = {year for year, v in columns if numbers(v) == {n}}
            if asked and years and not asked & years:
                return {"status": "rejected", "reason": f"{n} belongs to {sorted(years)}, not {sorted(asked)}"}
        for i in order:
            if claimed <= numbers(chunks[i].text):
                c = chunks[i]
                return {"status": "answered", "answer": text, "reason": "",
                        "citation": {"doc": c.doc, "page": c.page, "text": c.text}}
        return {"status": "rejected", "reason": f"numbers not in any source: {sorted(claimed)}"}

    def widen(state: State) -> State:
        return {"k": 9, "steps": [*state["steps"], f"retry with more sources ({state['reason']})"]}

    def refuse(state: State) -> State:
        return {"answer": REFUSAL, "citation": None, "steps": [*state["steps"], f"refused: {state['reason']}"]}

    def route(state: State) -> str:
        if state["status"] == "answered":
            return END
        return "widen" if state.get("k", 5) == 5 else "refuse"

    graph = StateGraph(State)
    for name, node in [("retrieve", retrieve), ("answer", answer), ("check", check), ("widen", widen), ("refuse", refuse)]:
        graph.add_node(name, node)
    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "answer")
    graph.add_edge("answer", "check")
    graph.add_conditional_edges("check", route, ["widen", "refuse", END])
    graph.add_edge("widen", "retrieve")
    graph.add_edge("refuse", END)
    return graph.compile()
