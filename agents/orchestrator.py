from graph.state import ResearchState
from agents.llm_config import get_llm
from pydantic import BaseModel, Field
from typing import Literal

class OrchestratorOutput(BaseModel):
    next_agent: Literal["web_search", "document_analysis", "synthesize", "end"] = Field(
        description="The next specialized agent to execute."
    )
    sub_questions: list[str] = Field(
        default=[], description="List of decomposed sub-questions to guide the research."
    )

async def orchestrator_node(state: ResearchState) -> dict:
    print("[Agent] Orchestrator: Planning research...")
    llm = get_llm(is_orchestrator=True)
    structured_llm = llm.with_structured_output(OrchestratorOutput)
    
    query = state.get("query", "")
    web_res = state.get("web_search_results", [])
    doc_res = state.get("document_results", [])
    feedback = state.get("critic_feedback", "")
    revi = state.get("revision_count", 0)
    
    prompt = f"""
    You are the central Research Orchestrator. 
    User Query: {query}
    Current state: we have {len(web_res)} web references and {len(doc_res)} document references.
    Revision Count: {revi}
    Critic feedback: {feedback}
    
    Based on the query, decide exactly what to do next:
    - If the query requires factual lookup on the live internet, select 'web_search'.
    - If the query references local documents, PDFs, or internal files, select 'document_analysis'.
    - If we received negative feedback from the critic, route back to the appropriate search.
    - If there is enough context to answer the question securely, pick 'synthesize'.
    """
    
    try:
        # LLMs don't always reliably output the explicit literal schemas if they are zero-shot 
        # so we offer a fallback if they crash the structured output
        result = await structured_llm.ainvoke(prompt)
        return {
            "next_agent": result.next_agent,
            "sub_questions": result.sub_questions
        }
    except Exception as e:
        print(f"Orchestrator Parsing Error: {e}. Defaulting routing.")
        # Fallback routing
        if not web_res: 
            return {"next_agent": "web_search", "sub_questions": [query]}
        return {"next_agent": "synthesize", "sub_questions": []}
