from mcp.server.fastmcp import FastMCP
import wikipedia

mcp = FastMCP("WikipediaSearch")

@mcp.tool()
def wikipedia_search(query: str) -> dict:
    """Search Wikipedia and return a page summary."""
    try:
        page = wikipedia.page(query, auto_suggest=True)
        return {
            "title": page.title,
            "summary": page.summary,
            "url": page.url
        }
    except wikipedia.exceptions.DisambiguationError as e:
        return {"error": f"Disambiguation error. Options: {e.options[:5]}"}
    except wikipedia.exceptions.PageError:
        return {"error": "Page not found."}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def wikipedia_get_section(title: str, section: str) -> str:
    """Get a specific section from a Wikipedia article."""
    try:
        page = wikipedia.page(title, auto_suggest=True)
        content = page.section(section)
        return content if content else "Section not found."
    except Exception as e:
        return f"Error: {e}"

if __name__ == "__main__":
    mcp.run(transport='stdio')
