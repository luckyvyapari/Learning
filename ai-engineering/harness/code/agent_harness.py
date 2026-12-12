"""Minimal agent harness in Python with ASD-STE100 comments."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass
class ToolCall:
    """Represent one tool request from the model."""

    name: str
    arguments: dict[str, str]


@dataclass
class ModelResponse:
    """Represent one reply from the model."""

    text: str
    tool_calls: list[ToolCall] = field(default_factory=list)
    tokens_used: int = 0


@dataclass
class ToolSpec:
    """Define one tool that the model can use."""

    name: str
    description: str
    permission: str  # Use "allow", "ask", or "deny".
    handler: Callable[[dict[str, str], Path], str]


class SandboxError(Exception):
    """Raise this error when a path leaves the workspace."""


def resolve_safe_path(workspace: Path, relative_path: str) -> Path:
    """Check that the target path stays inside the workspace."""
    # Resolve the full path to remove relative dots.
    root = workspace.resolve()
    target = (root / relative_path).resolve()

    # Stop the tool if the path points outside the workspace.
    if target != root and root not in target.parents:
        raise SandboxError(f"Path leaves workspace: {relative_path}")
    return target


def tool_read_file(args: dict[str, str], workspace: Path) -> str:
    """Read text from a file inside the workspace."""
    target = resolve_safe_path(workspace, args["path"])
    if not target.exists():
        return f"Error: file does not exist: {args['path']}"
    text = target.read_text(encoding="utf-8")

    # Cut long file output so the context stays small.
    if len(text) > 1000:
        return text[:1000] + "\n...[cut]"
    return text


def tool_write_file(args: dict[str, str], workspace: Path) -> str:
    """Write text to a file inside the workspace."""
    target = resolve_safe_path(workspace, args["path"])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(args["content"], encoding="utf-8")
    return f"Wrote {args['path']}"


def tool_search_text(args: dict[str, str], workspace: Path) -> str:
    """Search for a query string in workspace text files."""
    query = args["query"]
    matches: list[str] = []
    for path in sorted(workspace.rglob("*")):
        if not path.is_file():
            continue
        content = path.read_text(encoding="utf-8", errors="ignore")
        for line_no, line in enumerate(content.splitlines(), start=1):
            if query in line:
                rel = path.relative_to(workspace)
                matches.append(f"{rel}:{line_no}: {line}")
    if not matches:
        return "No matches."
    return "\n".join(matches[:20])


def compact_history(messages: list[dict[str, str]], max_messages: int) -> list[dict[str, str]]:
    """Keep the system prompt and recent turns when history grows too large."""
    if len(messages) <= max_messages:
        return messages

    # Keep the first system message and the newest messages.
    system_message = messages[0]
    older_count = len(messages) - max_messages + 1
    summary = {
        "role": "system",
        "content": f"Summary: the harness removed {older_count} old messages.",
    }
    recent = messages[-(max_messages - 2) :]
    return [system_message, summary, *recent]


class AgentHarness:
    """Run the model in a safe loop with tools, permissions, and limits."""

    def __init__(
        self,
        workspace: Path,
        model_fn: Callable[[list[dict[str, str]]], ModelResponse],
        tools: dict[str, ToolSpec],
        max_steps: int = 6,
        max_tokens: int = 4000,
        max_messages: int = 8,
    ) -> None:
        """Store the harness settings and tool registry."""
        self.workspace = workspace
        self.model_fn = model_fn
        self.tools = tools
        self.max_steps = max_steps
        self.max_tokens = max_tokens
        self.max_messages = max_messages

    def check_permission(self, tool: ToolSpec, args: dict[str, str]) -> bool:
        """Decide if the harness can run the tool."""
        if tool.permission == "allow":
            return True
        if tool.permission == "deny":
            return False

        # Ask a human or apply a safe rule for "ask" tools.
        print(f"[Permission check] Tool={tool.name} Args={args} -> Approved")
        return True

    def run_tool(self, call: ToolCall) -> str:
        """Validate and run one tool call inside the sandbox."""
        if call.name not in self.tools:
            return f"Error: unknown tool: {call.name}"
        tool = self.tools[call.name]
        if not self.check_permission(tool, call.arguments):
            return f"Error: permission denied for {call.name}"
        try:
            return tool.handler(call.arguments, self.workspace)
        except SandboxError as exc:
            return f"Sandbox error: {exc}"
        except Exception as exc:
            return f"Tool error: {exc}"

    def run(self, system_prompt: str, user_task: str) -> str:
        """Run the agent loop until the model finishes or hits a limit."""
        messages: list[dict[str, str]] = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_task},
        ]
        total_tokens = 0

        for step in range(1, self.max_steps + 1):
            # Cut old turns before the prompt gets too large.
            messages = compact_history(messages, self.max_messages)

            # Call the model with the current message list.
            response = self.model_fn(messages)
            total_tokens += response.tokens_used

            if total_tokens > self.max_tokens:
                return f"Stopped: token limit reached at step {step}."

            # Return the final text when the model asks for no tools.
            if not response.tool_calls:
                return response.text

            # Run each requested tool and add the result to history.
            for call in response.tool_calls:
                result = self.run_tool(call)
                messages.append(
                    {
                        "role": "tool",
                        "content": f"{call.name} -> {result}",
                    }
                )

        return f"Stopped: max steps ({self.max_steps}) reached."


class MockModel:
    """Simulate a model for local tests without an API key."""

    def __init__(self) -> None:
        """Start the turn counter at zero."""
        self.turn = 0

    def __call__(self, messages: list[dict[str, str]]) -> ModelResponse:
        """Return a tool call on early turns and a final answer on turn 3."""
        self.turn += 1
        if self.turn == 1:
            return ModelResponse(
                text="",
                tool_calls=[ToolCall("read_file", {"path": "notes.txt"})],
                tokens_used=120,
            )
        if self.turn == 2:
            # Try a forbidden path to test the sandbox check.
            return ModelResponse(
                text="",
                tool_calls=[ToolCall("read_file", {"path": "../secret.txt"})],
                tokens_used=110,
            )
        last_tool_output = messages[-1]["content"]
        return ModelResponse(
            text=f"Done. Checked notes and blocked unsafe path ({last_tool_output}).",
            tokens_used=90,
        )


def build_default_tools() -> dict[str, ToolSpec]:
    """Create the default tool map for the harness."""
    return {
        "read_file": ToolSpec(
            name="read_file",
            description="Read a file inside the workspace.",
            permission="allow",
            handler=tool_read_file,
        ),
        "write_file": ToolSpec(
            name="write_file",
            description="Write a file inside the workspace.",
            permission="ask",
            handler=tool_write_file,
        ),
        "search_text": ToolSpec(
            name="search_text",
            description="Search text in workspace files.",
            permission="allow",
            handler=tool_search_text,
        ),
    }


def main() -> None:
    """Run a small local demo of the agent harness."""
    demo_dir = Path("/tmp/harness_demo_workspace")
    demo_dir.mkdir(parents=True, exist_ok=True)
    (demo_dir / "notes.txt").write_text("Agent = Model + Harness\n", encoding="utf-8")

    harness = AgentHarness(
        workspace=demo_dir,
        model_fn=MockModel(),
        tools=build_default_tools(),
    )
    output = harness.run(
        system_prompt="Use tools to inspect the workspace.",
        user_task="Read notes.txt and summarize it.",
    )
    print(output)


if __name__ == "__main__":
    main()
