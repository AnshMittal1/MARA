from langgraph.graph import StateGraph, START, END
from graph.state import ResearchState
from graph.routing import route_after_orchestrator, route_after_critic

from agents.orchestrator import orchestrator_node
from agents.web_search_agent import web_search_node
from agents.document_analyst_agent import document_analyst_node
from agents.critic_agent import critic_node
from agents.synthesizer import synthesizer_node

def build_research_graph():
    builder = StateGraph(ResearchState)
    
    # 1. Add Nodes
    builder.add_node("orchestrator", orchestrator_node)
    builder.add_node("web_search_agent", web_search_node)
    builder.add_node("document_analyst_agent", document_analyst_node)
    builder.add_node("critic_agent", critic_node)
    builder.add_node("synthesizer", synthesizer_node)
    
    # 2. Add Edges
    builder.add_edge(START, "orchestrator")
    
    # Conditional edge from orchestrator
    builder.add_conditional_edges(
        "orchestrator", 
        route_after_orchestrator,
        {
            "web_search_agent": "web_search_agent",
            "document_analyst_agent": "document_analyst_agent",
            "critic_agent": "critic_agent",
            "synthesizer": "synthesizer",
            "orchestrator": "orchestrator",
            END: END
        }
    )
    
    # Standard edges from workers to critic
    builder.add_edge("web_search_agent", "critic_agent")
    builder.add_edge("document_analyst_agent", "critic_agent")
    
    # Conditional edge from critic
    builder.add_conditional_edges(
        "critic_agent",
        route_after_critic,
        {
            "orchestrator": "orchestrator",
            "synthesizer": "synthesizer"
        }
    )
    
    # Final edge
    builder.add_edge("synthesizer", END)
    
    # Compile
    app = builder.compile()
    return app
