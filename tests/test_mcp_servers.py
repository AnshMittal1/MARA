import pytest
from mcp_servers.tavily_server import tavily_search, tavily_extract
from mcp_servers.arxiv_server import arxiv_search
from mcp_servers.wikipedia_server import wikipedia_search, wikipedia_get_section
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

def test_wikipedia_search():
    result = wikipedia_search("Quantum Mechanics")
    assert "error" not in result
    assert "title" in result
    assert "summary" in result
    assert len(result["summary"]) > 50

def test_arxiv_search():
    results = arxiv_search("quantum computing", max_results=1)
    assert len(results) >= 1
    assert "title" in results[0]
    assert "abstract" in results[0]

def test_tavily_search():
    # Only test if api key is provided
    from dotenv import load_dotenv
    load_dotenv()
    
    if os.getenv("TAVILY_API_KEY"):
        results = tavily_search("fastmcp python library", max_results=1)
        assert type(results) == list
    else:
        pytest.skip("TAVILY_API_KEY not set")
