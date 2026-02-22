from typing import TypedDict, List
from langgraph.graph import StateGraph, END

from agents.planner import planner_agent
from agents.retriever import retriever_agent
from agents.reasoner import reasoner_agent
from agents.writer import writer_agent
from agents.reflector import reflector_agent


# -----------------------------
# Global Research State
# -----------------------------
class ResearchState(TypedDict):
    query: str
    mode: str
    plan: str
    documents: List[str]
    arxiv_papers: List[dict]  # papers metadata
    analysis: str
    answer: str
    final_answer: str


# -----------------------------
# Finalize Node (sets final_answer from answer)
# -----------------------------
def finalize_node(state: ResearchState) -> ResearchState:
    """
    Copies answer to final_answer if final_answer is not set.
    This handles cases where writer is the last node i.e., fast and research.
    """
    if not state.get("final_answer"):
        return {
            **state,
            "final_answer": state.get("answer", "")
        }
    return state


# Conditional Graph Routing
def router(state: ResearchState):
    mode = state["mode"]

    if mode == "fast":
        return "writer"

    if mode in ("research", "reflect"):
        return "planner"

    return "planner"


def after_writer_router(state: ResearchState):
    """Decides whether to reflect or finalize"""
    if state["mode"] == "reflect":
        return "reflector"
    return "finalize"


# -----------------------------
# Build LangGraph
# -----------------------------
graph = StateGraph(ResearchState)

graph.add_node("planner", planner_agent)
graph.add_node("retriever", retriever_agent)
graph.add_node("reasoner", reasoner_agent)
graph.add_node("writer", writer_agent)
graph.add_node("reflector", reflector_agent)
graph.add_node("finalize", finalize_node)  # to generate final output

graph.add_node("router", lambda state: state)

graph.set_entry_point("router")

graph.add_conditional_edges(
    "router",
    router,
    {
        "planner": "planner",
        "writer": "writer"
    }
)

graph.add_edge("planner", "retriever")
graph.add_edge("retriever", "reasoner")
graph.add_edge("reasoner", "writer")

# Updated routing after writer
graph.add_conditional_edges(
    "writer",
    after_writer_router,
    {
        "reflector": "reflector",
        "finalize": "finalize"  # Go to finalize instead of END
    }
)

graph.add_edge("reflector", END)
graph.add_edge("finalize", END)  # Finalize goes to END

langgraph_app = graph.compile()