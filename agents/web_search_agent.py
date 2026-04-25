from graph.state import ResearchState
from agents.llm_config import get_llm
from agents.mcp_client import setup_mcp_client
from langgraph.prebuilt import create_react_agent

async def web_search_node(state: ResearchState) -> dict:
    print("[Agent] Web Search: Connecting to tools...")
    llm = get_llm()
    sub_questions = state.get("sub_questions", [state.get("query")])
    query_str = "\n".join(sub_questions)

    try:
        async with setup_mcp_client() as client:
            tools = await client.aget_tools()
            web_tools = [t for t in tools if "tavily" in t.name.lower() or "arxiv" in t.name.lower()]
            
            if not web_tools:
                return {"web_search_results": [{"source": "system", "content": "Failed to load web tools.", "url": ""}]}
                
            agent = create_react_agent(llm, tools=web_tools)
            
            prompt = f"""
            Answer the following research questions using your web search tools:
            {query_str}
            """
            
            result = await agent.ainvoke({"messages": [("user", prompt)]})
            final_message = result["messages"][-1].content
            
            return {
                "web_search_results": [{"source": "web_search_agent", "content": final_message, "url": "ReAct Context"}]
            }
    except Exception as e:
        print(f"Error in web search agent: {e}")
        return {"web_search_results": [{"source": "error", "content": str(e), "url": None}]}
