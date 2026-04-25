from typing import Annotated, TypedDict, List, Optional
import operator

class ResearchState(TypedDict, total=False):
    # Core
    query: str
    messages: Annotated[list, operator.add]        # Full message history
    
    # Planning
    sub_questions: List[str]                        # Decomposed sub-tasks
    active_agent: str                               # Currently executing agent
    
    # Agent Outputs
    web_search_results: Annotated[List[dict], operator.add]   # {source, content, url}
    document_results: Annotated[List[dict], operator.add]     # {source, content, page}
    critic_feedback: Optional[str]                  # Critique + fact-check notes
    revision_count: int                             # Revision loop counter
    
    # Final
    final_answer: Optional[str]
    citations: List[str]
    confidence_score: float
    
    # Control
    next_agent: str                                 # Routing decision
    is_complete: bool
