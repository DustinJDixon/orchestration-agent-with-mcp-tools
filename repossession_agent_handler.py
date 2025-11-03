import os
from dotenv import load_dotenv

from agents.repossession_agent import create_repossession_agent
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from config import create_session_manager

# Load from .env file (for local development)
load_dotenv()

app = BedrockAgentCoreApp()

MEMORY_ID = os.getenv("BEDROCK_AGENTCORE_REPOSSESSION_MEMORY_ID")
REGION = os.getenv("AWS_REGION", "us-east-1")


@app.entrypoint
def invoke(payload, context):
    """
    Entrypoint for the repossession agent.

    Args:
        payload: Request payload containing the prompt
        context: Execution context with session information

    Returns:
        Dict: Response containing the agent's output
    """
    user_prompt = payload.get("prompt", "")

    session_id = getattr(context, 'session_id', 'default')

    actor_id = (
        context.headers.get('X-Amzn-Bedrock-AgentCore-Runtime-Custom-Actor-Id', 'user')
        if hasattr(context, 'headers')
        else 'user'
    )

    # Set up memory if configured
    if MEMORY_ID:
        try:
            session_manager = create_session_manager(
                session_id=session_id,
                actor_id=actor_id,
                region=REGION,
                memory_id=MEMORY_ID
            )
            agent = create_repossession_agent(session_manager=session_manager)
        except Exception as e:
            print(f"Warning: Memory setup failed: {e}. Running without memory.")
            agent = create_repossession_agent()
    else:
        agent = create_repossession_agent()

    # Execute the agent
    result = agent(user_prompt)

    return {"response": result.message.get('content', [{}])[0].get('text', str(result))}


if __name__ == "__main__":
    app.run()
