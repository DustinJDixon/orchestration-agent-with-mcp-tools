import os
from strands import Agent
from strands.tools.mcp import MCPClient
from mcp import stdio_client, StdioServerParameters
from tools import websearch

SYSTEM_PROMPT = """You are a helpful orchestration assistant with access to multiple capabilities:

1. **Web Search**: Search the web for information using DuckDuckGo
2. **Repossession Document Parser**: Parse and extract data from Statement of Repossession documents

## How to Route Requests:

**Use Repossession Agent when:**
- User provides a repossession statement document to parse
- User wants to extract data from a repossession statement
- User wants to validate if a statement is complete
- User wants to identify which state's format a document uses
- User asks questions about parsing or understanding repossession statements

**Use Web Search when:**
- User needs general information from the internet
- User wants current news or facts
- User asks about topics not related to document parsing

## Important:
The repossession agent is a **document parser**, not a document generator.
It reads and extracts data from existing statements - it does NOT create new statements.

Be helpful and route requests to the appropriate specialized capability."""

MODEL_ID = os.getenv("MODEL", "us.anthropic.claude-3-7-sonnet-20250219-v1:0")

# Create MCP client for repossession agent
# This uses the experimental managed integration feature
repossession_mcp_client = MCPClient(
    lambda: stdio_client(
        StdioServerParameters(
            command="python",
            args=["mcp_servers/repossession_agent_mcp.py"]
        )
    ),
    prefix="repossession"  # Prefix tools to avoid naming conflicts
)


def create_orchestration_agent(session_manager=None):
    """
    Create the main orchestration agent with access to:
    - Web search tool
    - Repossession agent (via MCP)
    """
    # Build tools list - using managed MCP integration (experimental)
    tools = [
        websearch,               # Direct tool
        repossession_mcp_client  # MCP tool provider (experimental)
    ]

    agent_kwargs = {
        "model": MODEL_ID,
        "system_prompt": SYSTEM_PROMPT,
        "tools": tools
    }

    if session_manager:
        agent_kwargs["session_manager"] = session_manager

    return Agent(**agent_kwargs)


orchestration_agent = create_orchestration_agent()