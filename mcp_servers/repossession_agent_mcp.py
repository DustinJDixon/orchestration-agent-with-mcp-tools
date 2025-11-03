#!/usr/bin/env python3
"""
MCP Server bridge for the Repossession Agent deployed on Bedrock AgentCore.

This server exposes the repossession agent as MCP tools that can be called
by other agents (like the orchestration agent).
"""
import os
import json
import uuid
from typing import Optional, Dict, Any
from mcp.server import Server
from mcp.types import Tool, TextContent
import boto3
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize MCP server
app = Server("repossession-agent")

# AWS Configuration
REGION = os.getenv("AWS_REGION", "us-east-1")
AGENT_ID = os.getenv("REPOSSESSION_AGENT_ID")  # Will be set after deployment

# Initialize boto3 client
bedrock_agent_runtime = None


def get_bedrock_client():
    """Lazy initialization of boto3 client."""
    global bedrock_agent_runtime
    if bedrock_agent_runtime is None:
        bedrock_agent_runtime = boto3.client(
            'bedrock-agent-runtime',
            region_name=REGION
        )
    return bedrock_agent_runtime


def invoke_repossession_agent(prompt: str, session_id: Optional[str] = None) -> str:
    """
    Invoke the deployed repossession agent via AgentCore.

    Args:
        prompt: The prompt to send to the agent
        session_id: Optional session ID for maintaining conversation context

    Returns:
        str: The agent's response
    """
    if not AGENT_ID:
        return "Error: REPOSSESSION_AGENT_ID not configured. Please deploy the agent first."

    try:
        client = get_bedrock_client()

        # Generate session ID if not provided
        if not session_id:
            session_id = f"mcp-session-{uuid.uuid4().hex}"

        # Invoke the agent
        response = client.invoke_agent(
            agentId=AGENT_ID,
            sessionId=session_id,
            inputText=prompt
        )

        # Extract the response text
        response_text = ""
        for event in response.get('completion', []):
            if 'chunk' in event:
                chunk_data = event['chunk']
                if 'bytes' in chunk_data:
                    response_text += chunk_data['bytes'].decode('utf-8')

        return response_text if response_text else "No response from agent"

    except Exception as e:
        return f"Error invoking repossession agent: {str(e)}"


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools provided by the repossession agent MCP server."""
    return [
        Tool(
            name="parse_repossession_statement",
            description=(
                "Parse a complete Statement of Repossession document and extract all structured data. "
                "Provide the full text of the repossession statement, and this tool will extract "
                "debtor info, creditor info, asset details, financial info, and legal information. "
                "Works with statements from all US states."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "document_text": {
                        "type": "string",
                        "description": "The full text content of the repossession statement document"
                    },
                    "session_id": {
                        "type": "string",
                        "description": "Optional session ID to maintain conversation context"
                    }
                },
                "required": ["document_text"]
            }
        ),
        Tool(
            name="extract_specific_fields",
            description=(
                "Extract specific fields from a repossession statement without parsing the entire document. "
                "Useful when you only need certain information like debtor_name, VIN, outstanding_balance, etc. "
                "Available fields: debtor_name, debtor_address, asset_description, vin, repossession_date, "
                "outstanding_balance, account_number, redemption_deadline, creditor_name, state."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "document_text": {
                        "type": "string",
                        "description": "The full text content of the repossession statement"
                    },
                    "fields": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of field names to extract (e.g., ['debtor_name', 'vin', 'outstanding_balance'])"
                    },
                    "session_id": {
                        "type": "string",
                        "description": "Optional session ID to maintain conversation context"
                    }
                },
                "required": ["document_text", "fields"]
            }
        ),
        Tool(
            name="validate_statement_completeness",
            description=(
                "Validate that a repossession statement contains all required information based on "
                "state laws and best practices. Returns missing required fields, missing recommended fields, "
                "and state-specific validation results."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "document_text": {
                        "type": "string",
                        "description": "The full text content of the repossession statement"
                    },
                    "state": {
                        "type": "string",
                        "description": "Optional two-letter state code (e.g., 'CA', 'TX'). Will auto-detect if not provided."
                    },
                    "session_id": {
                        "type": "string",
                        "description": "Optional session ID to maintain conversation context"
                    }
                },
                "required": ["document_text"]
            }
        ),
        Tool(
            name="identify_document_state",
            description=(
                "Identify which US state's repossession statement format is being used. "
                "Different states have different requirements and formats. "
                "Returns state code, state name, confidence level, and state-specific requirements."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "document_text": {
                        "type": "string",
                        "description": "The full text content of the repossession statement"
                    },
                    "session_id": {
                        "type": "string",
                        "description": "Optional session ID to maintain conversation context"
                    }
                },
                "required": ["document_text"]
            }
        ),
        Tool(
            name="ask_repossession_agent",
            description=(
                "Ask the repossession document parsing agent any question about parsing statements, "
                "extracting data, or understanding repossession document requirements. "
                "Use this for general questions or complex parsing tasks that don't fit other tools."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "The question or request for the repossession agent"
                    },
                    "document_text": {
                        "type": "string",
                        "description": "Optional: Include the document text if your question is about a specific document"
                    },
                    "session_id": {
                        "type": "string",
                        "description": "Optional session ID to maintain conversation context"
                    }
                },
                "required": ["question"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> list[TextContent]:
    """Handle tool calls by delegating to the repossession agent."""

    if name == "parse_repossession_statement":
        document_text = arguments['document_text']
        prompt = f"""Please parse this Statement of Repossession document and extract all structured data:

--- DOCUMENT START ---
{document_text}
--- DOCUMENT END ---

Use your parse_repossession_statement tool to extract all information and return it in structured format.
"""
        response = invoke_repossession_agent(prompt, arguments.get('session_id'))
        return [TextContent(type="text", text=response)]

    elif name == "extract_specific_fields":
        document_text = arguments['document_text']
        fields = arguments['fields']
        prompt = f"""Please extract the following specific fields from this repossession statement:

Fields to extract: {', '.join(fields)}

--- DOCUMENT START ---
{document_text}
--- DOCUMENT END ---

Use your extract_key_fields tool with these specific fields: {fields}
"""
        response = invoke_repossession_agent(prompt, arguments.get('session_id'))
        return [TextContent(type="text", text=response)]

    elif name == "validate_statement_completeness":
        document_text = arguments['document_text']
        state = arguments.get('state')
        prompt = f"""Please validate that this repossession statement contains all required information:

{f"State: {state}" if state else "State: (please auto-detect)"}

--- DOCUMENT START ---
{document_text}
--- DOCUMENT END ---

Use your validate_statement_completeness tool to check for required and recommended fields{f" for {state} state" if state else ""}.
"""
        response = invoke_repossession_agent(prompt, arguments.get('session_id'))
        return [TextContent(type="text", text=response)]

    elif name == "identify_document_state":
        document_text = arguments['document_text']
        prompt = f"""Please identify which US state's repossession statement format is being used in this document:

--- DOCUMENT START ---
{document_text}
--- DOCUMENT END ---

Use your identify_document_state tool to determine the state and provide confidence level.
"""
        response = invoke_repossession_agent(prompt, arguments.get('session_id'))
        return [TextContent(type="text", text=response)]

    elif name == "ask_repossession_agent":
        question = arguments['question']
        document_text = arguments.get('document_text')
        session_id = arguments.get('session_id')

        if document_text:
            prompt = f"""{question}

--- DOCUMENT START ---
{document_text}
--- DOCUMENT END ---
"""
        else:
            prompt = question

        response = invoke_repossession_agent(prompt, session_id)
        return [TextContent(type="text", text=response)]

    else:
        return [TextContent(
            type="text",
            text=f"Unknown tool: {name}"
        )]


async def main():
    """Run the MCP server."""
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
