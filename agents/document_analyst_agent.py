from graph.state import ResearchState
from agents.llm_config import get_llm
from agents.mcp_client import setup_mcp_client
from langgraph.prebuilt import create_react_agent

async def document_analyst_node(state: ResearchState) -> dict:
    print("[Agent] Document Analyst: Connecting to tools...")
    llm = get_llm()
    sub_questions = state.get("sub_questions", [state.get("query")])
    query_str = "\n".join(sub_questions)

    try:
        async with setup_mcp_client() as client:
            tools = await client.aget_tools()
            doc_tools = [t for t in tools if "rag" in t.name.lower() or "wikipedia" in t.name.lower()]
            
            if not doc_tools:
                return {"document_results": [{"source": "system", "content": "Failed to load document tools.", "page": 0}]}
                
            agent = create_react_agent(llm, tools=doc_tools)
            
            prompt = f"""
            Answer the following research questions reading through the documents available in your tools:
            {query_str}
            """
            
            result = await agent.ainvoke({"messages": [("user", prompt)]})
            final_message = result["messages"][-1].content
            
            return {
                "document_results": [{"source": "document_agent", "content": final_message, "page": 1}]
            }
    except Exception as e:
        print(f"Error in document analyst agent: {e}")
        return {"document_results": [{"source": "error", "content": str(e), "page": None}]}
