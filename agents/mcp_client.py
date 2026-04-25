import os
from langchain_mcp_adapters.client import MultiServerMCPClient

def setup_mcp_client() -> MultiServerMCPClient:
    """
    Creates and returns a configured MultiServerMCPClient bridging all our tool servers.
    We use the virtual environment's python executable to ensure dependencies resolve.
    """
    # Assuming code is run from the root of the project
    python_exec = os.path.abspath(".venv/bin/python")
    
    # Fallback to standard python if venv not active
    if not os.path.exists(python_exec):
        python_exec = "python"
        
    client = MultiServerMCPClient({
        "tavily": {
            "command": python_exec,
            "args": ["mcp_servers/tavily_server.py"],
            "transport": "stdio",
        },
        "arxiv": {
            "command": python_exec,
            "args": ["mcp_servers/arxiv_server.py"],
            "transport": "stdio",
        },
        "wikipedia": {
            "command": python_exec,
            "args": ["mcp_servers/wikipedia_server.py"],
            "transport": "stdio",
        },
        "rag": {
            "command": python_exec,
            "args": ["mcp_servers/rag_server.py"],
            "transport": "stdio",
        }
    })
    
    return client
