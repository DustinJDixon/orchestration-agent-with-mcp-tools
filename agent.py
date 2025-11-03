import os
from dotenv import load_dotenv

from agents.orchestration_agent import create_orchestration_agent
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from bedrock_agentcore.tools.code_interpreter_client import CodeInterpreter
from config import create_session_manager

# Load from .env file (for local development)
load_dotenv()

app = BedrockAgentCoreApp()

MEMORY_ID = os.getenv("BEDROCK_AGENTCORE_MEMORY_ID")
REGION = os.getenv("AWS_REGION", "us-east-1")

ci_sessions = {}
current_session = None

@app.entrypoint
def invoke(payload, context):
    global current_session

    user_prompt = payload.get("prompt", "")

    session_id = getattr(context, 'session_id', 'default')
    current_session = session_id

    actor_id = (
        context.headers.get('X-Amzn-Bedrock-AgentCore-Runtime-Custom-Actor-Id', 'user')
        if hasattr(context, 'headers')
        else 'user'
    )

    if MEMORY_ID:
        try:
            session_manager = create_session_manager(
                session_id=session_id,
                actor_id=actor_id,
                region=REGION,
                memory_id=MEMORY_ID
            )
            agent = create_orchestration_agent(session_manager=session_manager)
        except Exception as e:
            print(f"Warning: Memory setup failed: {e}. Running without memory.")
            agent = create_orchestration_agent()
    else:
        agent = create_orchestration_agent()

    result = agent(user_prompt)
    return {"response": result.message.get('content', [{}])[0].get('text', str(result))}

if __name__ == "__main__":
    app.run()