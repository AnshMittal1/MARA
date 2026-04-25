import os
from mcp.server.fastmcp import FastMCP
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP("TavilySearch")

@mcp.tool()
def tavily_search(query: str, max_results: int = 5) -> list[dict]:
    """
    Search the web for current information.
    Returns: list of {title, url, content, score}
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return [{"error": "TAVILY_API_KEY not set"}]
    
    client = TavilyClient(api_key=api_key)
    try:
        results = client.search(query, max_results=max_results)
        return results.get("results", [])
    except Exception as e:
        return [{"error": str(e)}]

@mcp.tool()
def tavily_extract(url: str) -> str:
    """Extract full text content from a specific URL."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return "Error: TAVILY_API_KEY not set"
        
    client = TavilyClient(api_key=api_key)
    try:
        results = client.extract(urls=[url])
        if "results" in results and len(results["results"]) > 0:
            return results["results"][0].get("raw_content", "No content found")
        return "No content found"
    except Exception as e:
        return f"Error: {e}"

if __name__ == "__main__":
    mcp.run(transport='stdio')
