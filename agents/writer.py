from utils.llm_hybrid import generate_response


def writer_agent(state: dict) -> dict:
    """
    Converts the research plan and synthesized analysis
    into a well-structured final research response.
    """

    query = state.get("query", "")
    plan = state.get("plan", "")
    analysis = state.get("analysis", "")
    arxiv_papers = state.get("arxiv_papers", [])
    mode = state.get("mode", "")

    # For research mode, format papers with full abstracts
    formatted_refs = ""
    if mode == "research" and arxiv_papers:
        formatted_refs = "\n\n---\n\n## 📚 Referenced Research Papers\n\n"
        for i, paper in enumerate(arxiv_papers, 1):
            title = paper.get("title", "Unknown")
            url = paper.get("url", "#")
            abstract = paper.get("abstract", "No abstract available")
            
            # Format each paper nicely
            formatted_refs += f"### {i}. [{title}]({url})\n\n"
            formatted_refs += f"**Abstract:** {abstract}\n\n"
        formatted_refs += "\n"

    prompt = f"""
Write an academic research response on: "{query}"

Research Plan:
{plan}

Synthesized Analysis:
{analysis}

Write a clear, structured response that:
- Summarizes the topic comprehensively
- Integrates insights from the analysis
- Uses formal academic tone
- Is suitable for a literature review

CRITICAL INSTRUCTIONS:
- Write ONLY the research content itself
- Do NOT include phrases like "Based on the user's query" or "Here is the answer"
- Do NOT explain why your answer is correct
- Do NOT mention agents, implementation, or meta-commentary
- Do NOT add preambles or conclusions about the writing process
- Begin directly with the research content

Start your response now:
"""

    answer = generate_response(prompt)
    
    # Clean up common meta-phrases
    meta_phrases = [
        "Based on the user's query",
        "Based on the research query",
        "Here is the answer",
        "Here is the research response",
        "The answer is correct because",
        "This answer is appropriate because",
    ]
    
    cleaned_answer = answer
    for phrase in meta_phrases:
        if cleaned_answer.strip().startswith(phrase):
            parts = cleaned_answer.split('\n', 1)
            if len(parts) > 1:
                cleaned_answer = parts[1].strip()

    # Add formatted references for research mode
    final_output = cleaned_answer
    if formatted_refs:
        final_output = cleaned_answer + "\n\n" + formatted_refs

    return {
        **state,
        "answer": final_output,
        "final_answer": final_output
    }