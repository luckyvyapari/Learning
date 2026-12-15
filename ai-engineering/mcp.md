# Model Context Protocol (MCP) — Complete Guide & End-to-End Example

## The Easiest Way to Remember

- **REST API:** Gives **your applications** access to functionality.
- **MCP:** Gives **AI applications** a standardized way to **discover and use** functionality.

> **Simple Hinglish:**  
> **REST API** = Developer ko pehle se pata hota hai kaunse endpoints call karne hain.  
> **MCP** = AI app khud MCP server se poochti hai *"tumhare paas kaunse tools/data hain?"* (`list_tools`), aur zaroorat padne par standard format mein call karti hai (`call_tool`).

---

## Why MCP Exists (The $N \times M$ Problem)

Without MCP, connecting $N$ AI apps (Claude, Cursor, custom FastAPI agents) to $M$ data sources/tools (Postgres, GitHub, Slack, Jira) requires $N \times M$ custom glue integrations.  
With **MCP**, each tool exposes **one MCP Server**, and any **MCP Client** (AI app) can discover and use it without custom per-app code.

---

## REST API vs MCP

| Aspect | REST API | MCP (Model Context Protocol) |
|---|---|---|
| **Built for** | Traditional apps & services | AI apps, LLM agents, IDEs |
| **Discovery** | Docs / OpenAPI read by a human dev | Dynamic runtime discovery (`tools/list`, `resources/list`) |
| **Invocation** | Hardcoded HTTP calls (`GET`/`POST`) | Model-driven tool calls (`tools/call`) with JSON Schema |
| **Primitives** | Endpoints + HTTP methods | **Tools** (actions), **Resources** (read-only data), **Prompts** (reusable templates) |
| **Transports** | HTTP/HTTPS | `stdio` (local subprocess) or **Streamable HTTP** (remote) |

---

## End-to-End Code Example (MCP Server + AI Client)

This end-to-end example shows:
1. **`mcp_server.py`** — An MCP server exposing a `get_order_status` tool and an `orders://policy` resource.
2. **`ai_mcp_client.py`** — An AI client that connects over `stdio`, **discovers** available tools dynamically, lets an LLM choose which tool to call, **executes** it on the MCP server, and returns the final answer.

### 1. MCP Server (`mcp_server.py`)

```python
from mcp.server.mcpserver import MCPServer  # mcp v2.x (v1.x used FastMCP)

mcp = MCPServer("OrdersServer")

ORDERS = {
    "ORD-101": {"status": "shipped", "eta": "2026-12-17", "total_inr": 2499},
    "ORD-102": {"status": "processing", "eta": "2026-12-19", "total_inr": 899},
}


@mcp.tool()
def get_order_status(order_id: str) -> dict:
    """Look up the current status and ETA for a customer order ID."""
    order = ORDERS.get(order_id.upper())
    if not order:
        return {"error": f"Order {order_id} not found"}
    return {"order_id": order_id.upper(), **order}


@mcp.resource("orders://policy")
def return_policy() -> str:
    """Read-only return policy context the AI client can attach."""
    return "Orders can be returned within 7 days of delivery."


if __name__ == "__main__":
    mcp.run(transport="stdio")
```

### 2. AI Application / MCP Client (`ai_mcp_client.py`)

```python
import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def mock_llm_decide(user_query: str, tools: list) -> dict | None:
    """Simulates an LLM inspecting discovered MCP tool schemas and picking a tool call."""
    for tool in tools:
        if "order" in user_query.lower() and tool.name == "get_order_status":
            return {"name": tool.name, "arguments": {"order_id": "ORD-101"}}
    return None


async def run_ai_with_mcp(user_query: str) -> str:
    server_params = StdioServerParameters(command="python3", args=["mcp_server.py"])

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # 1. Handshake
            await session.initialize()

            # 2. Discover tools dynamically from the MCP server
            tools_resp = await session.list_tools()
            print("Discovered tools:", [t.name for t in tools_resp.tools])

            # 3. Ask the LLM which tool to call using the discovered schemas
            tool_call = mock_llm_decide(user_query, tools_resp.tools)
            if not tool_call:
                return "No tool needed."

            # 4. Execute the tool via the standardized MCP protocol
            result = await session.call_tool(tool_call["name"], arguments=tool_call["arguments"])
            tool_output = result.content[0].text
            print("MCP tool result:", tool_output)

            # 5. Feed tool output back to LLM for the final user-facing answer
            data = json.loads(tool_output)
            return f"Order {data['order_id']} is currently {data['status']} (ETA: {data['eta']})."


if __name__ == "__main__":
    answer = asyncio.run(run_ai_with_mcp("Where is my order ORD-101?"))
    print("Final AI Answer:", answer)
```

> **Install & Run:** `pip install mcp` then `python3 ai_mcp_client.py` (the client automatically spawns `mcp_server.py` over `stdio`).

---

## Real-World Use Cases

- **Coding Agents (Claude Code / Cursor / Antigravity):** Connect to GitHub, Postgres, Sentry, or Figma MCP servers so the agent can inspect live issues, DB schemas, and designs.
- **Enterprise AI Assistants:** Expose internal HR, ERP, or GST/invoice APIs behind one authenticated MCP server with RBAC and audit logging.
- **Zero-Glue Tool Upgrades:** Add a new tool to the MCP server once, and every connected AI app discovers it immediately via `list_tools()` without redeploying the AI clients.
