#!/usr/bin/env python3
"""
Simple test script for the repossession statement parser.

This script tests the parsing tools locally without requiring deployment.
"""

from tools.repossession_tools import (
    parse_repossession_statement,
    extract_key_fields,
    validate_statement_completeness,
    identify_document_state,
    extract_to_json
)
import json


def load_sample_document(filepath):
    """Load a sample document from file."""
    with open(filepath, 'r') as f:
        return f.read()


def test_full_parse(document_text):
    """Test full document parsing."""
    print("=" * 80)
    print("TEST: Full Document Parsing")
    print("=" * 80)

    result = parse_repossession_statement(document_text)
    print(json.dumps(result, indent=2, default=str))
    print()


def test_specific_fields(document_text):
    """Test extracting specific fields."""
    print("=" * 80)
    print("TEST: Extract Specific Fields")
    print("=" * 80)

    fields = ["debtor_name", "vin", "outstanding_balance", "state"]
    result = extract_key_fields(document_text, fields)
    print(json.dumps(result, indent=2, default=str))
    print()


def test_validation(document_text, state=None):
    """Test document validation."""
    print("=" * 80)
    print(f"TEST: Validate Completeness{f' for {state}' if state else ''}")
    print("=" * 80)

    result = validate_statement_completeness(document_text, state)
    print(json.dumps(result, indent=2, default=str))
    print()


def test_state_identification(document_text):
    """Test state identification."""
    print("=" * 80)
    print("TEST: Identify Document State")
    print("=" * 80)

    result = identify_document_state(document_text)
    print(json.dumps(result, indent=2, default=str))
    print()


def test_json_extraction(document_text):
    """Test JSON extraction."""
    print("=" * 80)
    print("TEST: Extract to JSON")
    print("=" * 80)

    result = extract_to_json(document_text)
    print(result)
    print()


def run_all_tests(document_text, state=None):
    """Run all parsing tests."""
    print("\n")
    print("*" * 80)
    print("REPOSSESSION STATEMENT PARSER - TEST SUITE")
    print("*" * 80)
    print()

    # Show document snippet
    print("Document Preview (first 200 chars):")
    print("-" * 80)
    print(document_text[:200] + "..." if len(document_text) > 200 else document_text)
    print("-" * 80)
    print()

    # Run tests
    test_state_identification(document_text)
    test_specific_fields(document_text)
    test_validation(document_text, state)
    test_full_parse(document_text)

    print("*" * 80)
    print("ALL TESTS COMPLETE")
    print("*" * 80)
    print()


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python test_parser.py <path_to_statement_file> [state_code]")
        print()
        print("Examples:")
        print("  python test_parser.py sample_statements/california_example.txt")
        print("  python test_parser.py sample_statements/texas_example.txt TX")
        print("  python test_parser.py my_document.txt CA")
        print()
        sys.exit(1)

    filepath = sys.argv[1]
    state = sys.argv[2] if len(sys.argv) > 2 else None

    try:
        document_text = load_sample_document(filepath)
        run_all_tests(document_text, state)
    except FileNotFoundError:
        print(f"Error: File not found: {filepath}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
