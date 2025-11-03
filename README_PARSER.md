# Repossession Statement Parser

A specialized AI agent that reads and extracts structured data from Statement of Repossession documents across all 50 US states.

## What It Does

✅ **Parses** Statement of Repossession documents
✅ **Extracts** structured data (debtor, creditor, asset, financial info)
✅ **Validates** completeness based on state requirements
✅ **Identifies** which US state's format is being used
✅ **Supports** all 50 states (currently configured: CA, TX, NY, FL)

❌ **Does NOT** generate or create new repossession statements

## Quick Start

### 1. Test Locally (No Deployment Needed)

```bash
# Install dependencies
uv sync

# Test with California sample
python test_parser.py sample_statements/california_example.txt

# Test with Texas sample
python test_parser.py sample_statements/texas_example.txt TX
```

### 2. Deploy to AgentCore

```bash
# Deploy repossession parser agent
agentcore launch --agent repossession_agent

# Get the agent ID from output, update .mcp.json
# Update the REPOSSESSION_AGENT_ID field

# Deploy orchestration agent
agentcore launch --agent test_agent
```

### 3. Use via API

```bash
# Test parsing via orchestration agent
SESSION_ID="test-$(python -c 'import uuid; print(uuid.uuid4().hex)')"

agentcore invoke --agent test_agent --session-id "$SESSION_ID" '{
  "prompt": "Parse this repossession statement: [paste document text here]"
}'
```

## Example Usage

### Parse a Complete Document

**Input** (via orchestration agent):
```
Parse this statement:

STATEMENT OF REPOSSESSION

Debtor: John Smith
Account: ACC-12345
Asset: 2019 Ford F-150
VIN: 1FTFW1E84LFA12345
Repossession Date: 2024-10-15
Outstanding Balance: $15,250.00
Creditor: Big Bank
State: California
Redemption Deadline: 2024-10-30
```

**Output** (JSON):
```json
{
  "debtor_info": {
    "name": "John Smith",
    "address": null,
    "contact": null
  },
  "creditor_info": {
    "name": "Big Bank",
    "address": null,
    "contact": null
  },
  "asset_info": {
    "description": "2019 Ford F-150",
    "vin": "1FTFW1E84LFA12345",
    "year_make_model": null
  },
  "repossession_details": {
    "date": "2024-10-15",
    "location": null,
    "reason": null
  },
  "financial_info": {
    "outstanding_balance": 15250.0,
    "account_number": "ACC-12345",
    "fees": null,
    "total_due": null
  },
  "legal_info": {
    "redemption_deadline": "2024-10-30",
    "has_redemption_rights": true,
    "state": "CA"
  },
  "document_metadata": {
    "parsed_at": "2024-11-02T12:30:00",
    "detected_state": "CA",
    "confidence": "high",
    "document_length": 245
  }
}
```

### Extract Specific Fields Only

**Prompt**:
```
Extract just the debtor name, VIN, and outstanding balance from this statement: [document]
```

**Tool Used**: `repossession_extract_specific_fields`

### Validate Document Completeness

**Prompt**:
```
Is this California repossession statement complete? [document]
```

**Tool Used**: `repossession_validate_statement_completeness`

## Available Tools

| Tool | Purpose |
|------|---------|
| `parse_repossession_statement` | Parse entire document, extract all data |
| `extract_key_fields` | Extract only specific fields (faster) |
| `validate_statement_completeness` | Check if all required fields present |
| `identify_document_state` | Detect which US state's format |
| `extract_to_json` | Convenience tool for JSON output |

## Architecture

```
User Input (Document Text)
    ↓
Orchestration Agent (test_agent)
    ↓
MCP Bridge (stdio)
    ↓
Repossession Agent (AgentCore)
    ↓
Parsing Tools (Python)
    ↓
Structured JSON Output
```

## Supported States

Currently configured states (easily extensible):

| State | Redemption Period | Days |
|-------|-------------------|------|
| California (CA) | Required | 15 |
| Texas (TX) | Required | 10 |
| New York (NY) | Required | 21 |
| Florida (FL) | Required | 10 |

To add more states, edit `tools/repossession_tools.py:15-21`

## Project Structure

```
.
├── agents/
│   ├── orchestration_agent.py      # Routes requests
│   └── repossession_agent.py       # Document parser agent
├── tools/
│   └── repossession_tools.py       # Parsing tools
├── mcp_servers/
│   └── repossession_agent_mcp.py   # MCP bridge
├── sample_statements/
│   ├── california_example.txt      # CA sample
│   └── texas_example.txt           # TX sample
├── test_parser.py                  # Local testing script
├── REPOSSESSION_PARSER_GUIDE.md   # Complete guide
├── CHANGES_SUMMARY.md              # What changed
└── README_PARSER.md                # This file
```

## Key Files

| File | Purpose |
|------|---------|
| `tools/repossession_tools.py` | Core parsing logic (5 tools) |
| `agents/repossession_agent.py` | Agent configuration |
| `mcp_servers/repossession_agent_mcp.py` | MCP server bridge |
| `test_parser.py` | Local testing (no deployment) |
| `sample_statements/*.txt` | Example documents |

## Testing

### Local Testing (Fast)

```bash
# Test California format
python test_parser.py sample_statements/california_example.txt

# Test Texas format
python test_parser.py sample_statements/texas_example.txt TX

# Test your own document
python test_parser.py path/to/your/document.txt
```

### Integration Testing (Requires Deployment)

```bash
# Test repossession agent directly
agentcore invoke --agent repossession_agent \
  --session-id "test-$(python -c 'import uuid; print(uuid.uuid4().hex)')" \
  "{\"prompt\":\"Parse: $(cat sample_statements/california_example.txt)\"}"

# Test via orchestration agent (MCP)
agentcore invoke --agent test_agent \
  --session-id "test-$(python -c 'import uuid; print(uuid.uuid4().hex)')" \
  "{\"prompt\":\"Parse: $(cat sample_statements/california_example.txt)\"}"
```

## Common Use Cases

### 1. Data Extraction
Extract structured data from paper/scanned statements (after OCR)

### 2. Compliance Checking
Validate statements contain all required fields per state law

### 3. Database Population
Parse statements and populate database with extracted data

### 4. State Identification
Determine which state's legal requirements apply

### 5. Document Validation
Check if statements are complete before processing

## Extending the Parser

### Add a New State

Edit `tools/repossession_tools.py`:

```python
STATE_PATTERNS = {
    "CA": {"name": "California", "requires_redemption_period": True, "redemption_days": 15},
    "IL": {"name": "Illinois", "requires_redemption_period": True, "redemption_days": 7},
    # Add your state here
}
```

### Add a New Extraction Pattern

Edit `tools/repossession_tools.py`, add helper function:

```python
def _extract_new_field(text: str) -> Optional[str]:
    """Extract new field from text."""
    pattern = r"field_name[:\s]+([^\n]+)"
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(1).strip() if match else None
```

### Add a New Tool

Create tool in `tools/repossession_tools.py`:

```python
@tool
def new_parser_tool(document_text: str) -> Dict[str, Any]:
    """Your new tool."""
    # Implementation
    pass
```

Then add to `agents/repossession_agent.py` tools list.

## Documentation

- **Complete Guide**: `REPOSSESSION_PARSER_GUIDE.md` - Detailed documentation
- **Changes Summary**: `CHANGES_SUMMARY.md` - What changed from previous version
- **Architecture**: `ARCHITECTURE.md` - System design
- **This README**: Quick reference and getting started

## Deployment

### Prerequisites

- AWS CLI configured
- Python 3.12+
- Docker
- `agentcore` CLI
- `uv` for dependencies

### Steps

1. **Install**: `uv sync`
2. **Deploy Agent**: `agentcore launch --agent repossession_agent`
3. **Update Config**: Add agent ID to `.mcp.json`
4. **Deploy Orchestrator**: `agentcore launch --agent test_agent`
5. **Test**: Run integration tests

See `REPOSSESSION_PARSER_GUIDE.md` for detailed deployment instructions.

## Monitoring

### View Logs

```bash
# Repossession agent logs
agentcore logs --agent repossession_agent --follow

# Orchestration agent logs
agentcore logs --agent test_agent --follow

# CloudWatch
aws logs tail /aws/bedrock-agentcore/runtimes/<agent-id>-DEFAULT --follow
```

### Check Status

```bash
# List all agents
agentcore list

# Describe specific agent
agentcore describe --agent repossession_agent
```

## Troubleshooting

### Issue: Parsing fails or returns incomplete data

**Solutions**:
- Check document format matches expected patterns
- Verify state is supported
- Add custom extraction patterns if needed
- Use `ask_repossession_agent` for complex cases

### Issue: State not detected

**Solutions**:
- Add explicit state name to document
- Update STATE_PATTERNS with more identifiers
- Manually specify state parameter

### Issue: MCP connection fails

**Solutions**:
- Verify REPOSSESSION_AGENT_ID in `.mcp.json`
- Check agent is deployed: `agentcore list`
- Test MCP server directly: `python mcp_servers/repossession_agent_mcp.py`

## Performance Tips

1. **Use specific field extraction** when you only need certain fields
2. **Batch process** documents with same session ID
3. **Use Haiku model** for simple extractions (faster, cheaper)
4. **Cache results** if parsing same document multiple times

## Security Considerations

- Documents contain PII - handle securely
- Enable encryption for memory
- Set appropriate retention periods
- Monitor access logs
- Follow state privacy laws

## Limitations

- **Text only**: No PDF/OCR support yet
- **Regex-based**: Pattern matching, not ML
- **State coverage**: Only 4 states fully configured
- **English only**: No multi-language support

## Future Enhancements

- [ ] OCR integration for scanned documents
- [ ] PDF parsing capability
- [ ] ML-based extraction for better accuracy
- [ ] All 50 states configured
- [ ] Multi-language support
- [ ] Confidence scoring improvements
- [ ] Bulk processing API
- [ ] Real-time validation webhook

## Contributing

To add new states or improve parsing:

1. Edit `tools/repossession_tools.py`
2. Add state to STATE_PATTERNS
3. Test with `test_parser.py`
4. Update documentation
5. Redeploy agent

## Support

For issues or questions:

1. Check logs: `agentcore logs --agent repossession_agent`
2. Test locally: `python test_parser.py <your_document>`
3. Review: `REPOSSESSION_PARSER_GUIDE.md`
4. Check sample documents for expected format

## License

[Your License]

## Related Projects

- [Strands Agents](https://strandsagents.com/) - Agent framework
- [Bedrock AgentCore](https://aws.amazon.com/bedrock/) - Deployment platform
- [Model Context Protocol](https://modelcontextprotocol.io/) - MCP standard

---

**Note**: This agent **parses existing statements**, it does **not generate new statements**. For document generation, you would need a separate tool or agent.
