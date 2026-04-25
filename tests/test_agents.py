import pytest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from graph.state import ResearchState
from agents.critic_agent import critic_node
from agents.orchestrator import orchestrator_node

@pytest.mark.asyncio
async def test_critic_agent_isolated():
    if not os.getenv("OPENROUTER_API_KEY"):
        pytest.skip("OPENROUTER_API_KEY not set")
        
    fake_state = {
        "query": "Is the sky blue?",
        "web_search_results": [{"source": "test", "content": "The sky is blue."}],
        "document_results": [],
        "revision_count": 0
    }
    
    result = await critic_node(fake_state)
    assert "critic_feedback" in result
    assert "confidence_score" in result
    assert result["confidence_score"] >= 0.0

@pytest.mark.asyncio
async def test_orchestrator_agent_isolated():
    if not os.getenv("OPENROUTER_API_KEY"):
        pytest.skip("OPENROUTER_API_KEY not set")
        
    fake_state = {
        "query": "Look up current weather in Tokyo.",
        "web_search_results": [],
        "document_results": [],
        "revision_count": 0
    }
    
    result = await orchestrator_node(fake_state)
    assert "next_agent" in result
    assert "sub_questions" in result
