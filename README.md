# Strands Agents with Bedrock AgentCore

A Bedrock AgentCore-powered agent with web search capabilities, deployed using the AgentCore CLI.

## Overview

This project demonstrates an agent deployment using:
- **AWS Bedrock AgentCore** for agent runtime and memory management
- **AgentCore CLI** for deployment and management
- **Docker/ECR** for containerized agent deployment
- **Strands Agents** framework for agent orchestration
- **Web Search** capabilities via DuckDuckGo

## Quick Start

### Prerequisites

- AWS CLI configured with appropriate credentials
- Python 3.12+
- Docker installed
- `agentcore` CLI installed (`pip install bedrock-agentcore`)
- `uv` for dependency management (or `pip`)

### 1. Install Dependencies

```bash
uv sync
# or: pip install -e .
```

### 2. Configure Environment

Create a `.env` file with your API keys:

```bash
ANTHROPIC_API_KEY=your_anthropic_key_here
AWS_REGION=us-east-1
AGENT_NAME=websearch_agent
```

### 3. Deploy the Agent

```bash
agentcore launch
```

This will:
- Build the Docker container
- Create ECR repository (if needed)
- Push the container image
- Create/update the agent runtime
- Create memory and memory strategies automatically
- Configure execution role

The `launch` command handles everything - no need to manually create memory or other resources.

### 4. Test Your Agent

```bash
agentcore invoke \
  --agent websearch_agent \
  --session-id "test-$(uuidgen | tr -d '-')" \
  '{"prompt":"Hello! Please introduce yourself."}'
```

**Note**: Session IDs must be at least 33 characters long.

## Project Structure

```
.
├── agents/                 # Agent implementation
│   └── orchestration_agent.py
├── tools/                  # Agent tools
│   └── websearch.py
├── config/                 # Configuration utilities
│   └── memory_config.py
├── .bedrock_agentcore/     # Container configuration (auto-generated)
│   └── websearch_agent/
│       └── Dockerfile
├── agent_handler.py        # Agent entry point
├── pyproject.toml          # Python dependencies
├── .bedrock_agentcore.yaml # AgentCore configuration
└── .env                    # Local environment variables
```

## Features

### Agent Capabilities
- Web search integration via DuckDuckGo
- Conversational memory (short-term and long-term)
- Semantic memory for user facts and preferences
- Automatic conversation summarization
- OpenTelemetry instrumentation

### Memory Strategies
- **STM (Short-Term Memory)**: Recent conversation context (10 messages, 4000 tokens)
- **LTM (Long-Term Memory)**: Extended conversation history (100 messages, 20000 tokens)
- **Semantic Memory**: User facts, preferences, and context stored via embeddings
- **Summarization**: Automatic conversation summarization using Claude

## Development

### Local Testing

You can test the agent handler locally:

```bash
# Set up environment
source .env  # or use dotenv

# Run the handler
python agent_handler.py
```

### Updating the Agent

After making code changes:

```bash
# Redeploy (builds new container and updates runtime)
agentcore launch

# Test the changes
agentcore invoke --agent websearch_agent --session-id "test-$(uuidgen | tr -d '-')" '{"prompt":"Test my changes"}'
```

### Viewing Logs

```bash
# View real-time logs
aws logs tail /aws/bedrock-agentcore/runtimes/$(agentcore list --format json | jq -r '.[0].agent_id')-DEFAULT --follow

# Or check the CloudWatch console
```

## Configuration

### .bedrock_agentcore.yaml

The AgentCore CLI uses this file to configure your agent deployment. Key settings:

- `platform`: Container platform (linux/arm64 or linux/amd64)
- `execution_role`: IAM role for agent execution (auto-created if not specified)
- `network_mode`: PUBLIC or VPC
- `memory.mode`: STM_AND_LTM, STM_ONLY, or NONE
- `observability.enabled`: Enable CloudWatch logging

### Environment Variables

The agent uses these environment variables (set in `.env` file):

- `ANTHROPIC_API_KEY`: Required for Claude API access
- `AWS_REGION`: AWS region for services (default: us-east-1)
- `AGENT_NAME`: Name of your agent
- `BEDROCK_AGENTCORE_MEMORY_ID`: Automatically set by AgentCore CLI after first deployment

## Common Commands

```bash
# List deployed agents
agentcore list

# Get agent details
agentcore describe --agent websearch_agent

# Invoke agent
agentcore invoke --agent websearch_agent --session-id "<session-id>" '{"prompt":"<your prompt>"}'

# View deployment status
agentcore status --agent websearch_agent

# Delete agent (keeps memory)
agentcore delete --agent websearch_agent
```

## Memory Management

### Viewing Memory

```bash
# Get memory ID from .bedrock_agentcore.yaml or setup output
MEMORY_ID="websearch_agent_memory-xxxxx"

# Describe memory
aws bedrock-agentcore describe-memory --memory-id $MEMORY_ID

# List memory strategies
aws bedrock-agentcore list-memory-strategies --memory-id $MEMORY_ID
```

### Clearing Memory

```bash
# Clear all events from memory (preserves strategies)
aws bedrock-agentcore delete-memory-events --memory-id $MEMORY_ID
```

## Troubleshooting

### "No endpoint found" Error

This usually means the agent hasn't been deployed yet or deployment failed.

**Fix**: Run `agentcore launch`

### Agent Returns 500 Error

Check CloudWatch logs for the actual error:

```bash
aws logs tail /aws/bedrock-agentcore/runtimes/<agent-id>-DEFAULT --follow
```

Common causes:
- Missing environment variables (check ANTHROPIC_API_KEY is set)
- Import errors in agent code
- Memory ID mismatch

### Container Build Fails

Check Docker is running and you have the right permissions:

```bash
docker ps  # Verify Docker is running
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <ecr-repo-url>
```

### Memory Not Found

Memory is created automatically during `agentcore launch`. If you're getting memory errors, check that:

1. The memory configuration in `.bedrock_agentcore.yaml` is correct
2. The agent was deployed successfully
3. Check the memory ID in `.bedrock_agentcore.yaml` under `memory.memory_id`

## Security

- **API Keys**: Store in `.env` file locally (never commit to git)
- **IAM Roles**: AgentCore CLI auto-creates execution roles with least-privilege permissions
- **ECR**: Container images stored securely in your AWS account
- **Network**: Agent can run in VPC or public mode
- **Secrets**: Consider using AWS Secrets Manager for production deployments

## Cleanup

### Delete Agent and Resources

```bash
agentcore destroy
```

This will delete the agent runtime, memory, and associated resources.

### Delete ECR Repository (Optional)

If you want to completely remove the container images:

```bash
aws ecr delete-repository --repository-name bedrock-agentcore-websearch_agent --force --region us-east-1
```

## Documentation

- [Bedrock AgentCore Docs](https://docs.aws.amazon.com/bedrock/)
- [AgentCore CLI Reference](https://pypi.org/project/bedrock-agentcore/)
- [Strands Agents](https://github.com/strands-ai/strands-agents)

## License

[Your License Here]

## Contributing

[Your Contributing Guidelines Here]
