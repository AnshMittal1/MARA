from langgraph.graph import END
from graph.state import ResearchState

def route_after_orchestrator(state: ResearchState) -> str:
    """Orchestrator decides which agent to activate next."""
    next_agent = state.get("next_agent", "end")
    
    if next_agent == "web_search":
        return "web_search_agent"
    elif next_agent == "document_analysis":
        return "document_analyst_agent"
    elif next_agent == "critic":
        return "critic_agent"
    elif next_agent == "synthesize":
        return "synthesizer"
    elif next_agent == "end":
        return END
    else:
        return "orchestrator"  # Re-route back if unclear

def route_after_critic(state: ResearchState) -> str:
    """After critic runs, decide to revise or finalize."""
    feedback = state.get("critic_feedback")
    revisions = state.get("revision_count", 0)
    
    needs_revision = feedback and "needs revision" in feedback.lower()
    
    if needs_revision and revisions < 2:
        return "orchestrator"   # Trigger additional evidence gathering
    else:
        return "synthesizer"    # Finalize
