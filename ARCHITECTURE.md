# Multi-Agent Architecture with MCP

## System Architecture

This project implements a multi-agent system with the following architecture:

```
┌──────────────────────────────────────────────────────────────────────┐
│                          User / Client                                │
└────────────────────────────┬─────────────────────────────────────────┘
                             │
                             │ AgentCore Invoke API
                             ▼
┌──────────────────────────────────────────────────────────────────────┐
│                   ORCHESTRATION AGENT                                 │
│                   (Bedrock AgentCore)                                 │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Agent: agents/orchestration_agent.py                        │   │
│  │  Handler: agent.py                                           │   │
│  │  Model: Claude Sonnet 3.7                                    │   │
│  │                                                               │   │
│  │  Tools Available:                                            │   │
│  │  ┌────────────────────────────────────────────────────────┐ │   │
│  │  │ 1. websearch (Direct Python Tool)                      │ │   │
│  │  │    - DuckDuckGo search                                 │ │   │
│  │  │    - tools/websearch.py                                │ │   │
│  │  └────────────────────────────────────────────────────────┘ │   │
│  │  ┌────────────────────────────────────────────────────────┐ │   │
│  │  │ 2. repossession_mcp_client (MCP Tool Provider)         │ │   │
│  │  │    - Connects via stdio MCP protocol                   │ │   │
│  │  │    - Strands MCPClient (experimental managed)          │ │   │
│  │  │    - Prefix: "repossession_"                           │ │   │
│  │  └────────────────────────────────────────────────────────┘ │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                        │
│  Memory: STM + LTM (websearch_agent_mem)                             │
│  Deployment: Docker/ECR → AgentCore Runtime                          │
└────────────────────────┬──────────────────┬────────────────────────────┘
                         │                  │
                         │                  │ MCP stdio Protocol
                         │                  ▼
                         │   ┌──────────────────────────────────────────┐
                         │   │    MCP SERVER BRIDGE                     │
                         │   │    (Local Process)                       │
                         │   │                                          │
                         │   │  Location:                               │
                         │   │    mcp_servers/repossession_agent_mcp.py │
                         │   │                                          │
                         │   │  Exposes MCP Tools:                      │
                         │   │    - generate_repossession_statement     │
                         │   │    - validate_repossession_info          │
                         │   │    - ask_repossession_agent              │
                         │   │                                          │
                         │   │  Transport: stdio (Standard I/O)         │
                         │   │  Config: .mcp.json                       │
                         │   └────────────────┬─────────────────────────┘
                         │                    │
                         │                    │ AWS Bedrock AgentCore API
                         │                    │ (boto3 client)
                         │                    ▼
                         │   ┌──────────────────────────────────────────┐
                         │   │   REPOSSESSION AGENT                     │
                         │   │   (Bedrock AgentCore)                    │
                         │   │                                          │
                         │   │  Agent: agents/repossession_agent.py     │
                         │   │  Handler: repossession_agent_handler.py  │
                         │   │  Model: Claude Sonnet 3.7                │
                         │   │                                          │
                         │   │  Tools:                                  │
                         │   │    - generate_statement                  │
                         │   │    - validate_repossession_info          │
                         │   │    - format_document                     │
                         │   │                                          │
                         │   │  Memory: STM + LTM (repossession_mem)    │
                         │   │  Deployment: Docker/ECR → AgentCore      │
                         │   └──────────────────────────────────────────┘
                         │
                         │ (Web Search)
                         ▼
                  ┌────────────────┐
                  │  DuckDuckGo    │
                  │  Search API    │
                  └────────────────┘
```

## Communication Flow

### Flow 1: Web Search Request

```
User → Orchestration Agent → websearch tool → DuckDuckGo → Response
```

### Flow 2: Repossession Statement Request

```
User
  → Orchestration Agent
    → repossession_mcp_client (MCPClient)
      → MCP Server Bridge (stdio)
        → AWS AgentCore API (boto3)
          → Repossession Agent Runtime
            → generate_statement tool
          ← Response
        ← Tool Result
      ← MCP Response
    ← Tool Output
  ← Final Response
```

## Component Details

### 1. Orchestration Agent
- **Purpose**: Main entry point for user requests
- **Routing**: Decides whether to use websearch or repossession agent
- **Tools**:
  - Direct: websearch
  - MCP: repossession agent tools (via MCP client)
- **Deployment**: AgentCore runtime (test_agent)

### 2. MCP Server Bridge
- **Purpose**: Expose repossession agent as MCP tools
- **Protocol**: MCP over stdio
- **Implementation**: Python FastMCP server
- **Location**: Runs as subprocess when orchestration agent starts
- **Authentication**: Uses AWS credentials for AgentCore API calls

### 3. Repossession Agent
- **Purpose**: Specialized agent for repossession document tasks
- **Independence**: Separate AgentCore deployment
- **Memory**: Own STM/LTM memory for conversation context
- **Tools**: Document generation, validation, formatting
- **Deployment**: AgentCore runtime (repossession_agent)

## Technology Stack

| Component | Technology |
|-----------|------------|
| Agent Framework | Strands Agents |
| Deployment Platform | AWS Bedrock AgentCore |
| Container Runtime | Docker + ECR |
| Language Model | Claude 3.7 Sonnet (Bedrock) |
| MCP Protocol | Model Context Protocol (stdio) |
| MCP SDK | mcp Python SDK |
| AWS SDK | boto3 |
| Web Search | DuckDuckGo (ddgs) |
| Memory | AgentCore STM + LTM |
| Infrastructure | AgentCore CLI |

## Design Patterns

### 1. Agent-to-Agent (A2A) via MCP
- Orchestration agent delegates to specialized agents
- Communication via standardized MCP protocol
- Loose coupling between agents

### 2. Separation of Concerns
- Orchestration: Routing and coordination
- Repossession Agent: Domain-specific tasks
- Web Search: Information retrieval

### 3. Independent Deployment
- Each agent deployed separately
- Independent scaling and updates
- Isolated failures

### 4. Tool Abstraction
- MCP tools abstract away deployment details
- Orchestration agent doesn't need to know where repossession agent runs
- Can swap implementations without changing orchestration agent

## Data Flow

### Request Path
```
HTTP/JSON → AgentCore → Orchestration Agent → Tool Selection →
  [MCP Bridge → Repossession Agent] OR [DuckDuckGo]
```

### Response Path
```
Tool Result → Orchestration Agent → AgentCore → HTTP/JSON Response
```

## Memory Architecture

### Orchestration Agent Memory
```
Memory ID: websearch_agent_mem
Strategies:
  - STM: Last 10 messages (4000 tokens)
  - LTM: Last 100 messages (20000 tokens)
  - Semantic: User facts and preferences
Scope: Orchestration context only
```

### Repossession Agent Memory
```
Memory ID: repossession_agent_memory
Strategies:
  - STM: Last 10 messages (4000 tokens)
  - LTM: Last 100 messages (20000 tokens)
  - Semantic: Repossession-specific context
Scope: Repossession tasks only
```

**Note**: Memories are isolated - orchestration agent memory is separate from repossession agent memory.

## Deployment Model

```
┌─────────────────────────────────────────────────┐
│           AWS Bedrock AgentCore                  │
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │  ECR Repository                            │ │
│  │    - test_agent:latest                     │ │
│  │    - repossession_agent:latest             │ │
│  └────────────────────────────────────────────┘ │
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │  Runtime: test_agent-XXXX                  │ │
│  │    Container: test_agent:latest            │ │
│  │    Memory: websearch_agent_mem             │ │
│  │    Role: execution_role                    │ │
│  └────────────────────────────────────────────┘ │
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │  Runtime: repossession_agent-XXXX          │ │
│  │    Container: repossession_agent:latest    │ │
│  │    Memory: repossession_agent_memory       │ │
│  │    Role: execution_role                    │ │
│  └────────────────────────────────────────────┘ │
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │  Memory Stores                             │ │
│  │    - websearch_agent_mem                   │ │
│  │    - repossession_agent_memory             │ │
│  └────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────┘
```

## Configuration Files

| File | Purpose |
|------|---------|
| `.bedrock_agentcore.yaml` | AgentCore deployment config for all agents |
| `.mcp.json` | MCP server configurations |
| `pyproject.toml` | Python dependencies and package config |
| `.env` | Environment variables (API keys, region, etc.) |
| `config/memory_config.py` | Reusable memory configuration |

## Security Model

### IAM Permissions

**Orchestration Agent Role:**
- AgentCore runtime execution
- CloudWatch logs write
- Bedrock model invocation
- (No permission to invoke repossession agent)

**Repossession Agent Role:**
- AgentCore runtime execution
- CloudWatch logs write
- Bedrock model invocation
- Access to repossession memory

**MCP Bridge:**
- Runs in orchestration agent container
- Uses orchestration agent IAM role
- Requires `bedrock-agent-runtime:InvokeAgent` permission for repossession agent

### Network Security
- Agents can run in VPC mode
- ECR repositories private to AWS account
- AgentCore API over HTTPS
- MCP communication via stdio (local process)

## Extensibility

### Adding New Agents
1. Create agent: `agents/new_agent.py`
2. Create handler: `new_agent_handler.py`
3. Add to `.bedrock_agentcore.yaml`
4. Create MCP bridge: `mcp_servers/new_agent_mcp.py`
5. Update `.mcp.json`
6. Update orchestration agent tools
7. Deploy: `agentcore launch --agent new_agent`

### Adding New Tools
**To Existing Agent:**
- Add tool to `tools/` directory
- Import in agent file
- Redeploy agent

**As MCP Tool:**
- Create MCP server in `mcp_servers/`
- Add to `.mcp.json`
- Update orchestration agent with new MCPClient

## Monitoring & Observability

### Logs
```bash
# Orchestration agent
aws logs tail /aws/bedrock-agentcore/runtimes/test_agent-XXXX-DEFAULT

# Repossession agent
aws logs tail /aws/bedrock-agentcore/runtimes/repossession_agent-XXXX-DEFAULT
```

### Metrics
- Tool invocation counts
- Latency per agent
- Memory usage
- Model token consumption

### Tracing
- OpenTelemetry instrumentation enabled
- End-to-end request tracing
- Tool call tracing

## Cost Structure

### Compute
- AgentCore runtime: Pay per invocation
- Container execution time

### Model Usage
- Claude API calls (both agents)
- Token-based pricing

### Storage
- Memory events (30-day retention)
- CloudWatch logs
- ECR storage

### Optimization Tips
1. Use Haiku model for simple tasks
2. Reduce memory retention period
3. Cache common responses
4. Batch similar requests

## Benefits of This Architecture

### Scalability
- Each agent scales independently
- Add new specialized agents without changing existing ones

### Maintainability
- Clear separation of concerns
- Changes to repossession logic don't affect orchestration
- Standard MCP protocol for all agent communication

### Testability
- Test agents independently
- Mock MCP responses
- Unit test tools separately

### Flexibility
- Swap agent implementations
- Change deployment targets
- Use different models per agent

### Reusability
- Repossession agent can be called by multiple orchestrators
- Tools can be shared across agents
- MCP bridges are reusable patterns
