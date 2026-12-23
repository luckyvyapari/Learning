"""LangGraph: pause for human approval, then continue. pip install langgraph"""

from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class State(TypedDict):
    amount: int
    status: str


def approve(state: State):
    answer = interrupt(f"Approve payment of {state['amount']}?")
    return {"status": "paid" if answer == "yes" else "rejected"}


def route(state: State):
    return "approve" if state["amount"] > 10000 else "auto"


def auto(state: State):
    return {"status": "paid"}


graph = StateGraph(State)
graph.add_node("approve", approve)
graph.add_node("auto", auto)
graph.add_conditional_edges(START, route)
graph.add_edge("approve", END)
graph.add_edge("auto", END)
app = graph.compile(checkpointer=InMemorySaver())

config = {"configurable": {"thread_id": "1"}}
print(app.invoke({"amount": 50000, "status": ""}, config)["__interrupt__"][0].value)
print(app.invoke(Command(resume="yes"), config)["status"])
