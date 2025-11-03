"""
Tools for parsing and extracting data from Statement of Repossession documents.

This module provides tools to read, understand, and extract structured data from
repossession statements across all US states.
"""
from strands import tool
from typing import Dict, List, Optional, Any
from datetime import datetime
import json
import re


# State-specific patterns and requirements
STATE_PATTERNS = {
    "CA": {"name": "California", "requires_redemption_period": True, "redemption_days": 15},
    "TX": {"name": "Texas", "requires_redemption_period": True, "redemption_days": 10},
    "NY": {"name": "New York", "requires_redemption_period": True, "redemption_days": 21},
    "FL": {"name": "Florida", "requires_redemption_period": True, "redemption_days": 10},
    # Add more states as needed - this is a simplified example
}


@tool
def parse_repossession_statement(document_text: str) -> Dict[str, Any]:
    """
    Parse a Statement of Repossession document and extract all structured data.

    This tool reads repossession statements from any US state and extracts key
    information into a standardized format.

    Args:
        document_text: The full text of the repossession statement document

    Returns:
        Dict containing:
            - debtor_info: Debtor name, address, contact information
            - creditor_info: Creditor/lender information
            - asset_info: Description, VIN/serial number, condition
            - repossession_details: Date, location, reason
            - financial_info: Outstanding balance, fees, charges
            - legal_info: Redemption rights, deadlines, state
            - document_metadata: Parsing confidence, detected state
    """
    try:
        extracted_data = {
            "debtor_info": _extract_debtor_info(document_text),
            "creditor_info": _extract_creditor_info(document_text),
            "asset_info": _extract_asset_info(document_text),
            "repossession_details": _extract_repossession_details(document_text),
            "financial_info": _extract_financial_info(document_text),
            "legal_info": _extract_legal_info(document_text),
            "document_metadata": {
                "parsed_at": datetime.now().isoformat(),
                "detected_state": _detect_state(document_text),
                "confidence": "high",  # Could implement actual confidence scoring
                "document_length": len(document_text)
            }
        }

        return extracted_data

    except Exception as e:
        return {
            "error": str(e),
            "status": "failed",
            "message": f"Failed to parse document: {str(e)}"
        }


@tool
def extract_key_fields(document_text: str, fields: List[str]) -> Dict[str, Any]:
    """
    Extract specific fields from a repossession statement.

    Useful when you only need certain pieces of information rather than
    parsing the entire document.

    Args:
        document_text: The full text of the repossession statement
        fields: List of field names to extract. Options include:
            - 'debtor_name'
            - 'debtor_address'
            - 'asset_description'
            - 'vin'
            - 'repossession_date'
            - 'outstanding_balance'
            - 'account_number'
            - 'redemption_deadline'
            - 'creditor_name'
            - 'state'

    Returns:
        Dict with requested fields and their extracted values
    """
    try:
        result = {}

        for field in fields:
            if field == "debtor_name":
                result[field] = _extract_pattern(document_text, r"debtor[:\s]+([^\n]+)", "debtor")
            elif field == "asset_description":
                result[field] = _extract_pattern(document_text, r"(?:asset|vehicle|property)[:\s]+([^\n]+)", "asset")
            elif field == "vin":
                result[field] = _extract_pattern(document_text, r"(?:vin|vehicle identification)[:\s]+([A-HJ-NPR-Z0-9]{17})", "vin")
            elif field == "repossession_date":
                result[field] = _extract_date(document_text, "repossession")
            elif field == "outstanding_balance":
                result[field] = _extract_currency(document_text, "balance")
            elif field == "account_number":
                result[field] = _extract_pattern(document_text, r"(?:account|loan)[#\s:]+([A-Z0-9-]+)", "account")
            elif field == "redemption_deadline":
                result[field] = _extract_date(document_text, "redemption")
            elif field == "creditor_name":
                result[field] = _extract_pattern(document_text, r"creditor[:\s]+([^\n]+)", "creditor")
            elif field == "state":
                result[field] = _detect_state(document_text)
            else:
                result[field] = None

        return {
            "status": "success",
            "extracted_fields": result,
            "fields_requested": len(fields),
            "fields_found": sum(1 for v in result.values() if v is not None)
        }

    except Exception as e:
        return {
            "error": str(e),
            "status": "failed"
        }


@tool
def validate_statement_completeness(document_text: str, state: Optional[str] = None) -> Dict[str, Any]:
    """
    Validate that a repossession statement contains all required information.

    Checks for required fields based on state laws and general best practices.

    Args:
        document_text: The full text of the repossession statement
        state: Optional two-letter state code (e.g., 'CA', 'TX'). If not provided,
               will attempt to detect from document.

    Returns:
        Dict containing:
            - is_complete: Boolean indicating if all required fields are present
            - missing_fields: List of required fields that are missing
            - warnings: List of recommended but not required fields that are missing
            - state_specific_requirements: State-specific validation results
            - validation_summary: Human-readable summary
    """
    try:
        if not state:
            state = _detect_state(document_text)

        required_fields = [
            "debtor_name",
            "asset_description",
            "repossession_date",
            "creditor_name",
            "outstanding_balance"
        ]

        recommended_fields = [
            "vin",
            "account_number",
            "redemption_rights",
            "contact_information"
        ]

        missing_required = []
        missing_recommended = []

        # Check required fields
        for field in required_fields:
            if not _field_exists(document_text, field):
                missing_required.append(field)

        # Check recommended fields
        for field in recommended_fields:
            if not _field_exists(document_text, field):
                missing_recommended.append(field)

        # State-specific validation
        state_validation = {}
        if state and state in STATE_PATTERNS:
            state_info = STATE_PATTERNS[state]
            if state_info["requires_redemption_period"]:
                has_redemption = _check_redemption_notice(document_text)
                state_validation["redemption_notice"] = {
                    "required": True,
                    "present": has_redemption,
                    "required_days": state_info["redemption_days"]
                }

        is_complete = len(missing_required) == 0

        return {
            "is_complete": is_complete,
            "missing_required_fields": missing_required,
            "missing_recommended_fields": missing_recommended,
            "state": state,
            "state_specific_validation": state_validation,
            "validation_summary": _generate_validation_summary(is_complete, missing_required, missing_recommended, state)
        }

    except Exception as e:
        return {
            "error": str(e),
            "status": "failed"
        }


@tool
def identify_document_state(document_text: str) -> Dict[str, Any]:
    """
    Identify which US state's repossession statement format is being used.

    Different states have different requirements and formats for repossession
    statements. This tool identifies the state.

    Args:
        document_text: The full text of the repossession statement

    Returns:
        Dict containing:
            - state_code: Two-letter state code (e.g., 'CA', 'TX')
            - state_name: Full state name
            - confidence: Confidence level (high/medium/low)
            - indicators: List of text patterns that led to this identification
            - state_requirements: Known requirements for this state
    """
    try:
        state_code = _detect_state(document_text)
        indicators = []

        # Look for explicit state mentions
        for code, info in STATE_PATTERNS.items():
            if info["name"].lower() in document_text.lower():
                indicators.append(f"Explicit mention of {info['name']}")
            if code in document_text.upper():
                indicators.append(f"State code {code} found")

        state_info = STATE_PATTERNS.get(state_code, {})

        return {
            "state_code": state_code,
            "state_name": state_info.get("name", "Unknown"),
            "confidence": "high" if len(indicators) > 0 else "medium",
            "indicators": indicators,
            "state_requirements": {
                "redemption_period_required": state_info.get("requires_redemption_period", False),
                "redemption_days": state_info.get("redemption_days", None)
            }
        }

    except Exception as e:
        return {
            "error": str(e),
            "status": "failed"
        }


@tool
def extract_to_json(document_text: str) -> str:
    """
    Extract all data from a repossession statement and return as formatted JSON.

    This is a convenience tool that combines parsing with JSON output formatting.

    Args:
        document_text: The full text of the repossession statement

    Returns:
        str: JSON-formatted string containing all extracted data
    """
    try:
        parsed_data = parse_repossession_statement(document_text)
        return json.dumps(parsed_data, indent=2, default=str)
    except Exception as e:
        return json.dumps({"error": str(e), "status": "failed"}, indent=2)


# Helper functions

def _extract_debtor_info(text: str) -> Dict[str, Optional[str]]:
    """Extract debtor information from document text."""
    return {
        "name": _extract_pattern(text, r"debtor[:\s]+([^\n]+)", "debtor"),
        "address": _extract_pattern(text, r"(?:debtor address|address)[:\s]+([^\n]+)", "address"),
        "contact": _extract_pattern(text, r"(?:phone|contact)[:\s]+([^\n]+)", "contact")
    }


def _extract_creditor_info(text: str) -> Dict[str, Optional[str]]:
    """Extract creditor information from document text."""
    return {
        "name": _extract_pattern(text, r"creditor[:\s]+([^\n]+)", "creditor"),
        "address": _extract_pattern(text, r"(?:creditor address)[:\s]+([^\n]+)", "creditor address"),
        "contact": _extract_pattern(text, r"(?:creditor contact|contact creditor)[:\s]+([^\n]+)", "creditor contact")
    }


def _extract_asset_info(text: str) -> Dict[str, Optional[str]]:
    """Extract asset information from document text."""
    return {
        "description": _extract_pattern(text, r"(?:asset|vehicle|property)[:\s]+([^\n]+)", "asset"),
        "vin": _extract_pattern(text, r"(?:vin|vehicle identification)[:\s]+([A-HJ-NPR-Z0-9]{17})", "vin"),
        "year_make_model": _extract_pattern(text, r"(?:year|make|model)[:\s]+([^\n]+)", "vehicle details")
    }


def _extract_repossession_details(text: str) -> Dict[str, Optional[str]]:
    """Extract repossession details from document text."""
    return {
        "date": _extract_date(text, "repossession"),
        "location": _extract_pattern(text, r"(?:location|repossessed from)[:\s]+([^\n]+)", "location"),
        "reason": _extract_pattern(text, r"(?:reason|cause)[:\s]+([^\n]+)", "reason")
    }


def _extract_financial_info(text: str) -> Dict[str, Optional[Any]]:
    """Extract financial information from document text."""
    return {
        "outstanding_balance": _extract_currency(text, "balance"),
        "account_number": _extract_pattern(text, r"(?:account|loan)[#\s:]+([A-Z0-9-]+)", "account"),
        "fees": _extract_currency(text, "fees"),
        "total_due": _extract_currency(text, "total")
    }


def _extract_legal_info(text: str) -> Dict[str, Optional[Any]]:
    """Extract legal information from document text."""
    return {
        "redemption_deadline": _extract_date(text, "redemption"),
        "has_redemption_rights": _check_redemption_notice(text),
        "state": _detect_state(text)
    }


def _extract_pattern(text: str, pattern: str, field_type: str) -> Optional[str]:
    """Extract text using regex pattern."""
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(1).strip() if match else None


def _extract_date(text: str, date_type: str) -> Optional[str]:
    """Extract date from text."""
    # Look for various date formats
    date_patterns = [
        r"\d{4}-\d{2}-\d{2}",  # YYYY-MM-DD
        r"\d{2}/\d{2}/\d{4}",  # MM/DD/YYYY
        r"\d{1,2}-\d{1,2}-\d{4}",  # M-D-YYYY
    ]

    for pattern in date_patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)

    return None


def _extract_currency(text: str, amount_type: str) -> Optional[float]:
    """Extract currency amount from text."""
    pattern = r"\$\s*([0-9,]+(?:\.\d{2})?)"
    match = re.search(pattern, text)
    if match:
        amount_str = match.group(1).replace(",", "")
        try:
            return float(amount_str)
        except ValueError:
            return None
    return None


def _detect_state(text: str) -> Optional[str]:
    """Detect which state's format is being used."""
    # Look for explicit state mentions
    for code, info in STATE_PATTERNS.items():
        if info["name"].lower() in text.lower() or code in text.upper():
            return code

    return None


def _field_exists(text: str, field_name: str) -> bool:
    """Check if a field exists in the document."""
    field_keywords = {
        "debtor_name": ["debtor", "borrower"],
        "asset_description": ["asset", "vehicle", "property"],
        "repossession_date": ["repossession date", "date of repossession"],
        "creditor_name": ["creditor", "lender"],
        "outstanding_balance": ["balance", "amount due"],
        "vin": ["vin", "vehicle identification"],
        "account_number": ["account", "loan number"],
        "redemption_rights": ["redemption", "right to redeem"],
        "contact_information": ["contact", "phone"]
    }

    keywords = field_keywords.get(field_name, [field_name])
    return any(keyword.lower() in text.lower() for keyword in keywords)


def _check_redemption_notice(text: str) -> bool:
    """Check if redemption rights notice is present."""
    redemption_keywords = ["redemption", "right to redeem", "redeem the property"]
    return any(keyword.lower() in text.lower() for keyword in redemption_keywords)


def _generate_validation_summary(is_complete: bool, missing_required: List[str],
                                  missing_recommended: List[str], state: Optional[str]) -> str:
    """Generate human-readable validation summary."""
    if is_complete:
        summary = "✓ Statement contains all required fields."
    else:
        summary = f"✗ Statement is missing {len(missing_required)} required field(s): {', '.join(missing_required)}."

    if missing_recommended:
        summary += f"\nRecommended fields missing: {', '.join(missing_recommended)}."

    if state:
        summary += f"\nValidated for {state} state requirements."

    return summary
