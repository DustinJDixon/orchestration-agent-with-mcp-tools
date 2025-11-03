# Repossession Statement Parser - Complete Guide

The Repossession Agent is a specialized document parsing system that **reads and extracts data** from Statement of Repossession documents from all 50 US states.

## Purpose

**What it does**: Parses repossession statements and extracts structured data
**What it doesn't do**: Generate or create new repossession statements

## Architecture

```
User submits document text
    ↓
Orchestration Agent
    ↓
MCP Bridge (repossession_agent_mcp.py)
    ↓
Repossession Agent (deployed on AgentCore)
    ↓
Parsing Tools (repossession_tools.py)
    ↓
Structured JSON Output
```

## Available Tools

### 1. parse_repossession_statement
**Purpose**: Parse entire document and extract all data

**Input**:
```python
{
    "document_text": "<full statement text>"
}
```

**Output** (JSON):
```json
{
    "debtor_info": {
        "name": "John Doe",
        "address": "123 Main St, City, ST 12345",
        "contact": "(555) 123-4567"
    },
    "creditor_info": {
        "name": "ABC Finance Co",
        "address": "456 Bank St",
        "contact": "(555) 987-6543"
    },
    "asset_info": {
        "description": "2018 Honda Civic",
        "vin": "1HGBH41JXMN109186",
        "year_make_model": "2018 Honda Civic"
    },
    "repossession_details": {
        "date": "2024-01-15",
        "location": "123 Main St",
        "reason": "Default on loan payments"
    },
    "financial_info": {
        "outstanding_balance": 12450.50,
        "account_number": "ACC-789456",
        "fees": 350.00,
        "total_due": 12800.50
    },
    "legal_info": {
        "redemption_deadline": "2024-01-30",
        "has_redemption_rights": true,
        "state": "CA"
    },
    "document_metadata": {
        "parsed_at": "2024-11-02T10:30:00",
        "detected_state": "CA",
        "confidence": "high",
        "document_length": 1250
    }
}
```

### 2. extract_specific_fields
**Purpose**: Extract only specific fields (faster than full parse)

**Available Fields**:
- `debtor_name`
- `debtor_address`
- `asset_description`
- `vin`
- `repossession_date`
- `outstanding_balance`
- `account_number`
- `redemption_deadline`
- `creditor_name`
- `state`

**Input**:
```python
{
    "document_text": "<statement text>",
    "fields": ["debtor_name", "vin", "outstanding_balance"]
}
```

**Output**:
```json
{
    "status": "success",
    "extracted_fields": {
        "debtor_name": "John Doe",
        "vin": "1HGBH41JXMN109186",
        "outstanding_balance": 12450.50
    },
    "fields_requested": 3,
    "fields_found": 3
}
```

### 3. validate_statement_completeness
**Purpose**: Check if statement contains all required fields

**Input**:
```python
{
    "document_text": "<statement text>",
    "state": "CA"  # Optional, will auto-detect
}
```

**Output**:
```json
{
    "is_complete": false,
    "missing_required_fields": ["vin", "redemption_deadline"],
    "missing_recommended_fields": ["contact_information"],
    "state": "CA",
    "state_specific_validation": {
        "redemption_notice": {
            "required": true,
            "present": true,
            "required_days": 15
        }
    },
    "validation_summary": "✗ Statement is missing 2 required field(s): vin, redemption_deadline.\\nRecommended fields missing: contact_information.\\nValidated for CA state requirements."
}
```

### 4. identify_document_state
**Purpose**: Identify which US state's format the document uses

**Input**:
```python
{
    "document_text": "<statement text>"
}
```

**Output**:
```json
{
    "state_code": "CA",
    "state_name": "California",
    "confidence": "high",
    "indicators": [
        "Explicit mention of California",
        "State code CA found"
    ],
    "state_requirements": {
        "redemption_period_required": true,
        "redemption_days": 15
    }
}
```

### 5. extract_to_json
**Purpose**: Convenience tool - parse and return formatted JSON

**Input**:
```python
{
    "document_text": "<statement text>"
}
```

**Output**: Pretty-printed JSON string (same structure as parse_repossession_statement)

## State Support

Currently configured states (easily extensible):

| State | Redemption Period | Days |
|-------|-------------------|------|
| California (CA) | Required | 15 |
| Texas (TX) | Required | 10 |
| New York (NY) | Required | 21 |
| Florida (FL) | Required | 10 |

### Adding More States

Edit `tools/repossession_tools.py:15-21`:

```python
STATE_PATTERNS = {
    "CA": {"name": "California", "requires_redemption_period": True, "redemption_days": 15},
    "IL": {"name": "Illinois", "requires_redemption_period": True, "redemption_days": 7},
    # Add more states...
}
```

## Usage Examples

### Example 1: Parse Complete Document

**Via Orchestration Agent**:
```bash
agentcore invoke --agent test_agent --session-id "test-abc123" '{
  "prompt": "Please parse this repossession statement:\n\nSTATEMENT OF REPOSSESSION\n\nDebtor: John Smith\nAccount: ACC-12345\nAsset: 2019 Ford F-150\nVIN: 1FTFW1E84LFA12345\nRepossession Date: 2024-10-15\nOutstanding Balance: $15,250.00\nCreditor: Big Bank Corp\nState: California\nRedemption Deadline: 2024-10-30"
}'
```

**Expected Output**: Complete structured JSON with all extracted fields

### Example 2: Extract Specific Fields

**Prompt**:
```
Extract just the debtor name, VIN, and balance from this statement:

[document text here]
```

**MCP Tool Used**: `repossession_extract_specific_fields`

### Example 3: Validate Completeness

**Prompt**:
```
Is this Texas repossession statement complete? Check for all required fields:

[document text here]
```

**MCP Tool Used**: `repossession_validate_statement_completeness` with state="TX"

### Example 4: Identify State

**Prompt**:
```
What state is this repossession statement from?

[document text here]
```

**MCP Tool Used**: `repossession_identify_document_state`

## Document Format Requirements

The parser can handle various formats, but works best with:

### Required Information
- Debtor name
- Asset description
- Repossession date
- Creditor name
- Outstanding balance

### Recommended Information
- VIN or serial number
- Account number
- Redemption rights notice
- Contact information

### Supported Date Formats
- `YYYY-MM-DD` (2024-01-15)
- `MM/DD/YYYY` (01/15/2024)
- `M-D-YYYY` (1-15-2024)

### Supported Currency Formats
- `$1,234.56`
- `$1234.56`
- `$ 1,234.56`

## Deployment

### Deploy the Agent

```bash
# Deploy repossession parser agent
agentcore launch --agent repossession_agent
```

### Configure MCP Server

After deployment, get the agent ID and update `.mcp.json`:

```json
{
  "mcpServers": {
    "repossession-agent": {
      "env": {
        "REPOSSESSION_AGENT_ID": "<your-agent-id>"
      }
    }
  }
}
```

### Test Directly

```bash
agentcore invoke --agent repossession_agent --session-id "test-$(uuidgen)" '{
  "prompt": "Parse this statement: [document text]"
}'
```

### Test via MCP (Orchestration Agent)

```bash
agentcore invoke --agent test_agent --session-id "test-$(uuidgen)" '{
  "prompt": "Parse this repossession statement: [document text]"
}'
```

## Extending the Parser

### Add New Field Extraction

Edit `tools/repossession_tools.py`, add to `extract_key_fields` tool:

```python
elif field == "new_field_name":
    result[field] = _extract_pattern(document_text, r"pattern", "field_type")
```

### Add New Extraction Pattern

Create helper function in `tools/repossession_tools.py`:

```python
def _extract_custom_field(text: str) -> Optional[str]:
    """Extract custom field from text."""
    pattern = r"your_regex_pattern"
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(1).strip() if match else None
```

### Add State-Specific Logic

Update validation logic in `validate_statement_completeness`:

```python
if state == "IL":
    # Illinois-specific validation
    if not _check_specific_requirement(document_text):
        errors.append("Missing Illinois-specific requirement")
```

## Integration with Orchestration Agent

The orchestration agent automatically routes document parsing requests to the repossession agent:

**Auto-routes to repossession agent when**:
- User provides a document to parse
- User asks to extract data from a statement
- User mentions "repossession statement" or "parse"

**Routes to web search when**:
- User asks general questions
- User wants to search for information online

## MCP Tools Available to Orchestration Agent

When calling from orchestration agent, tools are prefixed with `repossession_`:

1. `repossession_parse_repossession_statement`
2. `repossession_extract_specific_fields`
3. `repossession_validate_statement_completeness`
4. `repossession_identify_document_state`
5. `repossession_ask_repossession_agent`

## Error Handling

### Common Errors

**"Error parsing document"**
- Check that document text is provided
- Ensure document contains some parseable fields
- Verify text encoding is UTF-8

**"State not detected"**
- Document may not contain state information
- Add explicit state mention to document
- Or specify state parameter manually

**"Field not found"**
- Field may not exist in document
- Check field name spelling
- Verify document uses expected format

### Debugging

Enable detailed logging:
```bash
# View agent logs
agentcore logs --agent repossession_agent --follow

# Check MCP server output
export REPOSSESSION_AGENT_ID=<agent-id>
python mcp_servers/repossession_agent_mcp.py
```

## Performance Optimization

### Use Specific Field Extraction
Instead of parsing entire document:
```python
# Fast - extract only needed fields
extract_specific_fields(doc, ["debtor_name", "vin"])

# Slow - parse everything
parse_repossession_statement(doc)
```

### Batch Processing
For multiple documents, maintain session:
```python
session_id = "batch-123"
for doc in documents:
    parse_statement(doc, session_id=session_id)
```

### Model Selection
For simple extractions, consider using Haiku:
```bash
# In .env
MODEL=us.anthropic.claude-3-5-haiku-20241022-v1:0
```

## Testing

### Unit Test a Tool

```bash
python -c "
from tools.repossession_tools import parse_repossession_statement

doc = '''
Debtor: Test User
Asset: 2020 Toyota Camry
Date: 2024-01-15
'''

result = parse_repossession_statement(doc)
print(result)
"
```

### Test End-to-End

```bash
# Create test document
cat > test_statement.txt << 'EOF'
STATEMENT OF REPOSSESSION

Debtor: Jane Doe
Address: 789 Oak Ave, Los Angeles, CA 90001
Account: ACC-555-123

Asset: 2021 Chevrolet Silverado
VIN: 1GCUYEED0MZ123456
Repossession Date: 2024-10-20
Outstanding Balance: $28,500.00

Creditor: Auto Finance LLC
Creditor Contact: (800) 555-1234

This notice is provided under California law.
You have the right to redeem the vehicle within 15 days.
Redemption Deadline: 2024-11-04
EOF

# Test via API
agentcore invoke --agent repossession_agent \
  --session-id "test-$(uuidgen)" \
  "{\"prompt\":\"Parse this: $(cat test_statement.txt)\"}"
```

## Best Practices

1. **Always provide complete documents** - Partial documents may have incomplete extractions
2. **Specify state when known** - Improves validation accuracy
3. **Use specific field extraction** - When you only need certain fields
4. **Validate before processing** - Use validate_statement_completeness first
5. **Handle missing fields gracefully** - Not all documents have all fields
6. **Preserve original documents** - Keep source for verification
7. **Use session IDs** - For conversation context across multiple documents

## Security Considerations

1. **PII Protection**: Documents contain sensitive personal information
   - Enable encryption for memory
   - Limit retention periods
   - Audit access logs

2. **Data Handling**:
   - Don't log full document content
   - Sanitize extracted data before external use
   - Follow state privacy laws

3. **Access Control**:
   - Use IAM policies to restrict agent access
   - Monitor invocation logs
   - Set up alerts for unusual patterns

## Troubleshooting

### Agent returns incomplete data

**Cause**: Document format not recognized

**Fix**:
1. Check if state is supported
2. Add state-specific patterns
3. Verify document structure matches expected format

### Extraction confidence is low

**Cause**: Document varies from standard format

**Fix**:
1. Review document structure
2. Add custom extraction patterns
3. Use `ask_repossession_agent` for custom parsing

### State detection fails

**Cause**: No state identifiers in document

**Fix**:
1. Add explicit state parameter
2. Update STATE_PATTERNS with more identifiers
3. Add state name or code to document

## Related Documentation

- **Architecture**: See `ARCHITECTURE.md` for system design
- **Deployment**: See `REPOSSESSION_AGENT_DEPLOYMENT.md` (needs update)
- **Quick Start**: See `QUICKSTART_REPOSSESSION.md` (needs update)

## Support

For issues or questions:
1. Check CloudWatch logs
2. Review error messages
3. Test tools individually
4. Check state support in STATE_PATTERNS

## Future Enhancements

Potential improvements:
- [ ] OCR support for image documents
- [ ] PDF parsing capability
- [ ] Machine learning-based field extraction
- [ ] Support for all 50 states
- [ ] Multi-language support
- [ ] Confidence scoring for extractions
- [ ] Structured output validation
- [ ] Automatic field correction
- [ ] Historical comparison across documents
- [ ] Bulk document processing API
