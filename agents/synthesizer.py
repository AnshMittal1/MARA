from graph.state import ResearchState
from agents.llm_config import get_llm

async def synthesizer_node(state: ResearchState) -> dict:
    print("[Agent] Synthesizer: Formatting final report...")
    llm = get_llm()
    
    query = state.get("query", "")
    web_res = state.get("web_search_results", [])
    doc_res = state.get("document_results", [])
    critique = state.get("critic_feedback", "")
    
    prompt = f"""
    You are the final output synthesizer.
    User Query: {query}
    Web Context: {web_res}
    Document Context: {doc_res}
    Critic's Notes: {critique}
    
    Use the context above to author a polished Markdown document answering the user's query exactly.
    Be heavily analytical and rely on the citations.
    """
    
    response = await llm.ainvoke(prompt)
    
    return {
        "final_answer": response.content,
        "citations": ["Auto-generated citation block"], 
        "confidence_score": state.get("confidence_score", 0.0)
    }
