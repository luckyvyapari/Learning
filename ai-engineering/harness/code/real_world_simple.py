"""Real-world simple Python harness for customer support refunds."""

from dataclasses import dataclass, field
from typing import Callable


# Store sample orders in memory for this demo.
ORDERS_DB = {
    "ORD-101": {"customer": "asha", "amount": 25, "days_ago": 4, "status": "delivered"},
    "ORD-102": {"customer": "ravi", "amount": 120, "days_ago": 5, "status": "delivered"},
    "ORD-103": {"customer": "neha", "amount": 40, "days_ago": 45, "status": "delivered"},
}

REFUND_LOG: list[dict[str, object]] = []


@dataclass
class ToolCall:
    """Represent one tool request from the model."""

    name: str
    arguments: dict[str, object]


@dataclass
class ModelResponse:
    """Represent one reply from the model."""

    text: str
    tool_calls: list[ToolCall] = field(default_factory=list)


@dataclass
class ToolSpec:
    """Define one support tool and its permission rule."""

    name: str
    permission: str  # Use "allow", "ask", or "deny".
    handler: Callable[[dict[str, object]], str]


def tool_get_order(args: dict[str, object]) -> str:
    """Read one order record by order id."""
    order_id = str(args["order_id"])
    order = ORDERS_DB.get(order_id)
    if not order:
        return f"Error: order {order_id} does not exist."
    return str(order)


def tool_issue_refund(args: dict[str, object]) -> str:
    """Issue a refund only when the order follows the 30-day policy."""
    order_id = str(args["order_id"])
    order = ORDERS_DB.get(order_id)
    if not order:
        return f"Error: order {order_id} does not exist."
    if int(order["days_ago"]) > 30:
        return f"Blocked: order {order_id} is older than 30 days."
    if order["status"] == "refunded":
        return f"Skipped: order {order_id} is already refunded."

    order["status"] = "refunded"
    REFUND_LOG.append({"order_id": order_id, "amount": order["amount"]})
    return f"Refunded ${order['amount']} for {order_id}."


class SupportHarness:
    """Run the support model with policy checks and human approval."""

    def __init__(
        self,
        model_fn: Callable[[list[dict[str, str]]], ModelResponse],
        tools: dict[str, ToolSpec],
        max_steps: int = 5,
    ) -> None:
        """Store the model, tool map, and step limit."""
        self.model_fn = model_fn
        self.tools = tools
        self.max_steps = max_steps

    def check_permission(self, tool: ToolSpec, args: dict[str, object]) -> bool:
        """Ask a human before a large refund or a write action."""
        if tool.permission == "allow":
            return True
        if tool.permission == "deny":
            return False

        order_id = str(args.get("order_id", ""))
        order = ORDERS_DB.get(order_id, {})
        amount = int(order.get("amount", 0))
        if amount > 50:
            print(f"[Human approval needed] Refund ${amount} for {order_id} -> Approved")
        else:
            print(f"[Auto-approved small refund] Refund ${amount} for {order_id}")
        return True

    def run(self, ticket: str) -> str:
        """Run the support loop until the model gives a final reply."""
        messages = [
            {"role": "system", "content": "Check the order before any refund."},
            {"role": "user", "content": ticket},
        ]

        for _ in range(self.max_steps):
            reply = self.model_fn(messages)
            if not reply.tool_calls:
                return reply.text

            for call in reply.tool_calls:
                tool = self.tools.get(call.name)
                if not tool:
                    result = f"Error: unknown tool {call.name}"
                elif not self.check_permission(tool, call.arguments):
                    result = f"Error: permission denied for {call.name}"
                else:
                    result = tool.handler(call.arguments)
                messages.append({"role": "tool", "content": f"{call.name} -> {result}"})

        return "Stopped: max steps reached."


class MockSupportModel:
    """Simulate a support model for two real-world ticket cases."""

    def __init__(self, order_id: str) -> None:
        """Store the order id for the test run."""
        self.order_id = order_id
        self.turn = 0

    def __call__(self, messages: list[dict[str, str]]) -> ModelResponse:
        """Look up the order on turn 1, request refund on turn 2, and reply on turn 3."""
        self.turn += 1
        if self.turn == 1:
            return ModelResponse("", [ToolCall("get_order", {"order_id": self.order_id})])
        if self.turn == 2:
            return ModelResponse("", [ToolCall("issue_refund", {"order_id": self.order_id})])
        return ModelResponse(f"Ticket result for {self.order_id}: {messages[-1]['content']}")


def main() -> None:
    """Run two support tickets through the simple Python harness."""
    tools = {
        "get_order": ToolSpec("get_order", "allow", tool_get_order),
        "issue_refund": ToolSpec("issue_refund", "ask", tool_issue_refund),
    }

    for order_id in ("ORD-102", "ORD-103"):
        harness = SupportHarness(model_fn=MockSupportModel(order_id), tools=tools)
        print(harness.run(f"Please refund order {order_id}."))


if __name__ == "__main__":
    main()
