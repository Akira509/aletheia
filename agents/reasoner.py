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
# Reasoning Agent
# -----------------------------
def reasoner_agent(state: ResearchState) -> ResearchState:
    """
    Synthesizes retrieved research documents to identify
    themes, trends, and research gaps.
    """

    documents = state["documents"]

    if not documents:
        return {
            **state,
            "analysis": "No documents were retrieved, so no analysis could be performed."
        }

    joined_docs = "\n\n".join(documents)

    prompt = f"""
You are synthesizing research on: "{state['query']}"

Below are research paper abstracts:

{joined_docs}

Provide a scholarly synthesis that:
1. Identifies major themes and trends
2. Compares different approaches
3. Highlights limitations in existing work
4. Identifies research gaps
5. Maintains an academic tone

IMPORTANT: Write ONLY the synthesis. Do NOT include:
- Phrases like "Based on the abstracts provided"
- Meta-commentary about your analysis process
- Explanations of why your answer is correct
- Any preamble or conclusion about the analysis itself

Just include the headings before starting any paragraph.

Begin directly with the synthesized content.
"""

    analysis = generate_response(prompt)

    return {
        **state,
        "analysis": analysis
    }