"""Real-world LangChain + LangGraph harness for customer support refunds."""

from typing import Annotated, Any, Literal, TypedDict

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages


# Store sample orders in memory for this demo.
ORDERS_DB = {
    "ORD-101": {"customer": "asha", "amount": 25, "days_ago": 4, "status": "delivered"},
    "ORD-102": {"customer": "ravi", "amount": 120, "days_ago": 5, "status": "delivered"},
    "ORD-103": {"customer": "neha", "amount": 40, "days_ago": 45, "status": "delivered"},
}

AUDIT_LOG: list[str] = []


@tool
def get_order(order_id: str) -> str:
    """Read one order record by order id."""
    order = ORDERS_DB.get(order_id)
    if not order:
        return f"Error: order {order_id} does not exist."
    return str(order)


@tool
def issue_refund(order_id: str) -> str:
    """Issue a refund only when the order follows the 30-day policy."""
    order = ORDERS_DB.get(order_id)
    if not order:
        return f"Error: order {order_id} does not exist."
    if int(order["days_ago"]) > 30:
        return f"Blocked: order {order_id} is older than 30 days."
    if order["status"] == "refunded":
        return f"Skipped: order {order_id} is already refunded."

    order["status"] = "refunded"
    return f"Refunded ${order['amount']} for {order_id}."


TOOLS = {
    "get_order": get_order,
    "issue_refund": issue_refund,
}

TOOL_PERMISSIONS = {
    "get_order": "allow",
    "issue_refund": "ask",
}


class SupportState(TypedDict):
    """Store messages, step count, and target order id."""

    messages: Annotated[list[AnyMessage], add_messages]
    steps: int
    max_steps: int


class MockLangChainSupportModel(BaseChatModel):
    """Simulate a LangChain chat model for support tickets."""

    order_id: str
    turn: int = 0

    @property
    def _llm_type(self) -> str:
        """Return the model type name."""
        return "mock-langchain-support-model"

    def _generate(
        self,
        messages: list[AnyMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        """Check order on turn 1, request refund on turn 2, and answer on turn 3."""
        self.turn += 1
        if self.turn == 1:
            msg = AIMessage(
                content="",
                tool_calls=[{"id": "c1", "name": "get_order", "args": {"order_id": self.order_id}}],
            )
        elif self.turn == 2:
            msg = AIMessage(
                content="",
                tool_calls=[
                    {"id": "c2", "name": "issue_refund", "args": {"order_id": self.order_id}}
                ],
            )
        else:
            msg = AIMessage(content=f"Ticket result for {self.order_id}: {messages[-1].content}")
        return ChatResult(generations=[ChatGeneration(message=msg)])


def make_graph(model: BaseChatModel):
    """Build the LangGraph workflow with permission and audit nodes."""

    def agent_node(state: SupportState) -> dict[str, Any]:
        reply = model.invoke(state["messages"])
        return {"messages": [reply], "steps": state["steps"] + 1}

    def tool_node(state: SupportState) -> dict[str, Any]:
        last_message = state["messages"][-1]
        out: list[ToolMessage] = []
        for call in getattr(last_message, "tool_calls", []):
            name = call["name"]
            args = call["args"]
            perm = TOOL_PERMISSIONS.get(name, "deny")
            if perm == "deny":
                result = f"Error: permission denied for {name}"
            else:
                if perm == "ask":
                    order = ORDERS_DB.get(str(args.get("order_id", "")), {})
                    amount = int(order.get("amount", 0))
                    if amount > 50:
                        print(f"[Human approval needed] Refund ${amount} -> Approved")
                    else:
                        print(f"[Auto-approved small refund] Refund ${amount}")
                result = str(TOOLS[name].invoke(args))
            out.append(ToolMessage(content=result, tool_call_id=call["id"]))
        return {"messages": out}

    def audit_node(state: SupportState) -> dict[str, Any]:
        last_output = state["messages"][-1].content
        AUDIT_LOG.append(str(last_output))
        return {"messages": [SystemMessage(content=f"Audit recorded: {last_output}")]}

    def route_after_agent(state: SupportState) -> Literal["tools", "__end__"]:
        if state["steps"] >= state["max_steps"]:
            return END
        if getattr(state["messages"][-1], "tool_calls", None):
            return "tools"
        return END

    graph = StateGraph(SupportState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)
    graph.add_node("audit", audit_node)
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", route_after_agent, {"tools": "tools", END: END})
    graph.add_edge("tools", "audit")
    graph.add_edge("audit", "agent")
    return graph.compile()


def main() -> None:
    """Run two support tickets through the LangGraph harness."""
    for order_id in ("ORD-102", "ORD-103"):
        app = make_graph(MockLangChainSupportModel(order_id=order_id))
        final_state = app.invoke(
            {
                "messages": [
                    SystemMessage(content="Check the order before any refund."),
                    HumanMessage(content=f"Please refund order {order_id}."),
                ],
                "steps": 0,
                "max_steps": 5,
            }
        )
        print(final_state["messages"][-1].content)


if __name__ == "__main__":
    main()
