from mcp.server.fastmcp import FastMCP
import arxiv

mcp = FastMCP("ArxivSearch")

@mcp.tool()
def arxiv_search(query: str, max_results: int = 5) -> list[dict]:
    """
    Search Arxiv for academic papers.
    Returns: list of {title, authors, abstract, url, published_date}
    """
    # Create client
    client = arxiv.Client()
    search = arxiv.Search(query=query, max_results=max_results, sort_by=arxiv.SortCriterion.Relevance)
    
    results = []
    try:
        for paper in client.results(search):
            results.append({
                "title": paper.title,
                "authors": [a.name for a in paper.authors],
                "abstract": paper.summary,
                "url": paper.pdf_url,
                "published_date": str(paper.published)
            })
    except Exception as e:
        results.append({"error": str(e)})
        
    return results

if __name__ == "__main__":
    mcp.run(transport='stdio')
