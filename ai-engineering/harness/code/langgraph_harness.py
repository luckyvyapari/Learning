"""LangGraph agent harness in Python with ASD-STE100 comments."""

from pathlib import Path
from typing import Annotated, Any, Literal, TypedDict

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages


WORKSPACE_DIR = Path("/tmp/langgraph_harness_workspace")


class SandboxError(Exception):
    """Raise this error when a path leaves the workspace."""


def resolve_safe_path(workspace: Path, relative_path: str) -> Path:
    """Check that the target path stays inside the workspace."""
    root = workspace.resolve()
    target = (root / relative_path).resolve()

    # Stop the tool if the path points outside the workspace.
    if target != root and root not in target.parents:
        raise SandboxError(f"Path leaves workspace: {relative_path}")
    return target


@tool
def read_file(path: str) -> str:
    """Read text from a file inside the workspace."""
    try:
        target = resolve_safe_path(WORKSPACE_DIR, path)
    except SandboxError as exc:
        return f"Sandbox error: {exc}"
    if not target.exists():
        return f"Error: file does not exist: {path}"
    text = target.read_text(encoding="utf-8")
    if len(text) > 1000:
        return text[:1000] + "\n...[cut]"
    return text


@tool
def write_file(path: str, content: str) -> str:
    """Write text to a file inside the workspace."""
    try:
        target = resolve_safe_path(WORKSPACE_DIR, path)
    except SandboxError as exc:
        return f"Sandbox error: {exc}"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Wrote {path}"


TOOLS = {
    "read_file": read_file,
    "write_file": write_file,
}

# Set one permission rule for each tool.
TOOL_PERMISSIONS = {
    "read_file": "allow",
    "write_file": "ask",
}


class HarnessState(TypedDict):
    """Store the shared state for the LangGraph loop."""

    messages: Annotated[list[AnyMessage], add_messages]
    steps: int
    max_steps: int


class MockToolChatModel(BaseChatModel):
    """Simulate a chat model with tool calls for local tests."""

    turn: int = 0

    @property
    def _llm_type(self) -> str:
        """Return the model type name."""
        return "mock-tool-chat-model"

    def _generate(
        self,
        messages: list[AnyMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        """Return tool calls on early turns and a final answer at the end."""
        self.turn += 1
        if self.turn == 1:
            msg = AIMessage(
                content="",
                tool_calls=[{"id": "call_1", "name": "read_file", "args": {"path": "notes.txt"}}],
            )
        elif self.turn == 2:
            # Try an unsafe path to test the sandbox check.
            msg = AIMessage(
                content="",
                tool_calls=[
                    {"id": "call_2", "name": "read_file", "args": {"path": "../secret.txt"}}
                ],
            )
        elif self.turn == 3:
            msg = AIMessage(
                content="",
                tool_calls=[
                    {
                        "id": "call_3",
                        "name": "write_file",
                        "args": {"path": "summary.txt", "content": "Agent = Model + Harness\n"},
                    }
                ],
            )
        else:
            last_text = messages[-1].content
            msg = AIMessage(content=f"Done. Last tool output: {last_text}")
        return ChatResult(generations=[ChatGeneration(message=msg)])


# Replace MockToolChatModel() with ChatOpenAI(...) or ChatAnthropic(...) for real APIs.
MODEL = MockToolChatModel()


def agent_node(state: HarnessState) -> dict[str, Any]:
    """Call the model and increase the step count."""
    reply = MODEL.invoke(state["messages"])
    return {
        "messages": [reply],
        "steps": state["steps"] + 1,
    }


def tool_node(state: HarnessState) -> dict[str, Any]:
    """Check permissions and run each requested tool."""
    last_message = state["messages"][-1]
    tool_messages: list[ToolMessage] = []

    for call in getattr(last_message, "tool_calls", []):
        name = call["name"]
        args = call["args"]
        call_id = call["id"]

        if name not in TOOLS:
            result = f"Error: unknown tool: {name}"
        elif TOOL_PERMISSIONS.get(name, "deny") == "deny":
            result = f"Error: permission denied for {name}"
        else:
            if TOOL_PERMISSIONS.get(name) == "ask":
                print(f"[Permission check] Tool={name} Args={args} -> Approved")
            result = str(TOOLS[name].invoke(args))

        tool_messages.append(ToolMessage(content=result, tool_call_id=call_id))

    return {"messages": tool_messages}


def verify_node(state: HarnessState) -> dict[str, Any]:
    """Check the workspace state after write actions."""
    summary_file = WORKSPACE_DIR / "summary.txt"
    if summary_file.exists() and summary_file.read_text(encoding="utf-8").strip():
        note = "Verification passed: summary.txt has text."
    else:
        note = "Verification note: summary.txt does not exist yet."
    return {"messages": [SystemMessage(content=note)]}


def route_after_agent(state: HarnessState) -> Literal["tools", "__end__"]:
    """Route to tools when tool calls exist and the step count is safe."""
    if state["steps"] >= state["max_steps"]:
        return END
    last_message = state["messages"][-1]
    if getattr(last_message, "tool_calls", None):
        return "tools"
    return END


def build_harness_graph():
    """Build and compile the LangGraph state graph."""
    graph = StateGraph(HarnessState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)
    graph.add_node("verify", verify_node)

    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", route_after_agent, {"tools": "tools", END: END})
    graph.add_edge("tools", "verify")
    graph.add_edge("verify", "agent")
    return graph.compile()


def main() -> None:
    """Run the LangGraph harness demo in a clean workspace."""
    WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
    (WORKSPACE_DIR / "notes.txt").write_text("Agent = Model + Harness\n", encoding="utf-8")

    app = build_harness_graph()
    final_state = app.invoke(
        {
            "messages": [
                SystemMessage(content="Use tools to read notes.txt and write summary.txt."),
                HumanMessage(content="Read notes.txt and save a short summary."),
            ],
            "steps": 0,
            "max_steps": 6,
        }
    )
    print(final_state["messages"][-1].content)


if __name__ == "__main__":
    main()
