"""
Reusable memory configuration for Strands agents with AgentCore
"""
import os
from typing import Dict, Optional
from bedrock_agentcore.memory.integrations.strands.config import (
    AgentCoreMemoryConfig,
    RetrievalConfig
)
from bedrock_agentcore.memory.integrations.strands.session_manager import (
    AgentCoreMemorySessionManager
)


def create_memory_config(
    session_id: str,
    actor_id: str = 'user',
    memory_id: Optional[str] = None,
    retrieval_configs: Optional[Dict[str, RetrievalConfig]] = None
) -> AgentCoreMemoryConfig:
    """
    Create a reusable AgentCore memory configuration.

    Args:
        session_id: Unique session identifier
        actor_id: Actor/user identifier (default: 'user')
        memory_id: AgentCore memory ID (default: from BEDROCK_AGENTCORE_MEMORY_ID env var)
        retrieval_configs: Custom retrieval configurations (default: standard user facts/preferences)

    Returns:
        AgentCoreMemoryConfig: Configured memory config
    """
    if memory_id is None:
        memory_id = os.getenv("BEDROCK_AGENTCORE_MEMORY_ID")

    if not memory_id:
        raise ValueError("BEDROCK_AGENTCORE_MEMORY_ID not set in environment or provided")

    # Default retrieval configurations
    if retrieval_configs is None:
        retrieval_configs = {
            f"/users/{actor_id}/facts": RetrievalConfig(top_k=3, relevance_score=0.5),
            f"/users/{actor_id}/preferences": RetrievalConfig(top_k=3, relevance_score=0.5)
        }

    return AgentCoreMemoryConfig(
        memory_id=memory_id,
        session_id=session_id,
        actor_id=actor_id,
        retrieval_config=retrieval_configs
    )


def create_session_manager(
    session_id: str,
    actor_id: str = 'user',
    region: Optional[str] = None,
    memory_id: Optional[str] = None,
    retrieval_configs: Optional[Dict[str, RetrievalConfig]] = None
) -> AgentCoreMemorySessionManager:
    """
    Create a reusable AgentCore session manager for Strands agents.

    Args:
        session_id: Unique session identifier
        actor_id: Actor/user identifier (default: 'user')
        region: AWS region (default: from AWS_REGION env var)
        memory_id: AgentCore memory ID (default: from BEDROCK_AGENTCORE_MEMORY_ID env var)
        retrieval_configs: Custom retrieval configurations (default: standard user facts/preferences)

    Returns:
        AgentCoreMemorySessionManager: Configured session manager
    """
    if region is None:
        region = os.getenv("AWS_REGION", "us-east-1")

    memory_config = create_memory_config(
        session_id=session_id,
        actor_id=actor_id,
        memory_id=memory_id,
        retrieval_configs=retrieval_configs
    )

    return AgentCoreMemorySessionManager(memory_config, region)
