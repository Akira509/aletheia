from typing import TypedDict, List
from utils.llm_hybrid import generate_response

# -----------------------------
# Shared Research State
# -----------------------------
class ResearchState(TypedDict):
    query: str
    plan: str
    documents: List[str]
    analysis: str
    final_answer: str


# -----------------------------
# Planner Agent
# -----------------------------
def planner_agent(state: ResearchState) -> ResearchState:
    """
    Generates a concise research plan for the given query.
    """

    query = state["query"]

    prompt = f"""
You are ALETHEIA, an autonomous research planner.

Topic: "{query}"

Create a concise research plan with:
- 4 to 6 bullet points only
- Short, clear phrasing
- No explanations
"""

    plan = generate_response(prompt)

    return {
        **state,
        "plan": plan
    }
