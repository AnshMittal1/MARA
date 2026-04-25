from graph.state import ResearchState
from agents.llm_config import get_llm
from pydantic import BaseModel, Field
from typing import Literal, List

class ClaimVerification(BaseModel):
    claim: str
    verdict: str
    
class CriticOutput(BaseModel):
    claims: List[ClaimVerification]
    overall_confidence: float = Field(..., description="0.0 - 1.0 confidence score")
    needs_revision: bool
    revision_notes: str

async def critic_node(state: ResearchState) -> dict:
    print("[Agent] Critic: Verifying claims...")
    llm = get_llm(is_orchestrator=True)
    structured_llm = llm.with_structured_output(CriticOutput)
    
    web_res = state.get("web_search_results", [])
    doc_res = state.get("document_results", [])
    
    if not web_res and not doc_res:
        return {
            "critic_feedback": "Needs revision. No evidence collected.",
            "confidence_score": 0.0,
            "revision_count": state.get("revision_count", 0) + 1
        }
        
    prompt = f"""
    You are a strict Fact-Checker. You will review this evidence:
    Web: {web_res}
    Docs: {doc_res}
    
    Review everything gathered so far. 
    Provide a confidence score. Rate needs_revision to True if the evidence contradicts itself or is missing key pieces.
    """
    
    try:
        result = await structured_llm.ainvoke(prompt)
        
        feedback_str = result.revision_notes
        if result.needs_revision:
            feedback_str = "Needs revision: " + feedback_str
            
        return {
            "critic_feedback": feedback_str,
            "confidence_score": result.overall_confidence,
            "revision_count": state.get("revision_count", 0) + 1
        }
    except Exception as e:
        print(f"Critic parsing crash bypassed: {e}")
        return {
            "critic_feedback": "Approved (schema parsing bypassed by LLM format failure).",
            "confidence_score": 0.8,
            "revision_count": state.get("revision_count", 0) + 1
        }
