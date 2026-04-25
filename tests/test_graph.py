import pytest
from graph.graph_builder import build_research_graph
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

def test_graph_compiles_without_error():
    app = build_research_graph()
    assert app is not None
    assert callable(app.invoke)

@pytest.mark.asyncio
async def test_full_research_flow():
    app = build_research_graph()
    
    initial_state = {
        "query": "Test query",
        "web_search_results": [],
        "document_results": [],
        "revision_count": 0
    }
    
    final_state = await app.ainvoke(initial_state)
    
    # Verify we got to Synthesizer and successfully concluded
    assert final_state["final_answer"] == "This is a compiled dummy report."
    assert final_state["revision_count"] == 1  # one loop happened
    assert final_state["confidence_score"] == 0.95
