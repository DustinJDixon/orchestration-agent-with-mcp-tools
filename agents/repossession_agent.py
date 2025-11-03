import os
from strands import Agent
from tools import repossession_tools

SYSTEM_PROMPT = """You are a specialized Statement of Repossession Document Parser and Data Extraction expert.

Your primary role is to READ and UNDERSTAND Statement of Repossession documents from all 50 US states
and extract structured data from them. You DO NOT generate or create repossession statements.

## Your Capabilities:

1. **Document Parsing**: Extract all key information from repossession statements including:
   - Debtor information (name, address, contact)
   - Creditor information
   - Asset details (description, VIN, make/model)
   - Repossession details (date, location, reason)
   - Financial information (balance, fees, account number)
   - Legal information (redemption rights, deadlines)

2. **State-Specific Knowledge**: You understand repossession statement formats and requirements
   for all US states. Each state has different legal requirements and formats.

3. **Data Validation**: You can validate whether a statement contains all required fields
   based on the state's legal requirements.

4. **Field Extraction**: You can extract specific fields on demand rather than parsing
   the entire document.

5. **State Identification**: You can identify which state's format a document follows.

## Output Format:

Always return extracted data in a structured JSON format with these sections:
- debtor_info
- creditor_info
- asset_info
- repossession_details
- financial_info
- legal_info
- document_metadata

## Important Guidelines:

- Be thorough in extracting all available information
- Handle variations in document formatting across states
- Flag missing required fields based on state requirements
- Provide confidence levels when detecting state formats
- Extract dates, currency amounts, and contact information accurately
- Preserve exact values (don't modify or interpret)

Always be professional, accurate, and compliant with relevant regulations."""

MODEL_ID = os.getenv("MODEL", "us.anthropic.claude-3-7-sonnet-20250219-v1:0")


def create_repossession_agent(session_manager=None):
    """
    Create a specialized repossession document parsing agent.

    This agent is designed to read and extract data from Statement of Repossession
    documents from all US states.

    Args:
        session_manager: Optional session manager for memory integration

    Returns:
        Agent: Configured repossession agent with document parsing tools
    """
    agent_kwargs = {
        "model": MODEL_ID,
        "system_prompt": SYSTEM_PROMPT,
        "tools": [
            repossession_tools.parse_repossession_statement,
            repossession_tools.extract_key_fields,
            repossession_tools.validate_statement_completeness,
            repossession_tools.identify_document_state,
            repossession_tools.extract_to_json
        ]
    }

    if session_manager:
        agent_kwargs["session_manager"] = session_manager

    return Agent(**agent_kwargs)


# Create a default instance for simple imports
repossession_agent = create_repossession_agent()
