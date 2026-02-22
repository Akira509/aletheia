import requests
from typing import TypedDict, List
import xml.etree.ElementTree as ET


# -----------------------------
# Shared Research State
# -----------------------------
class ResearchState(TypedDict):
    query: str
    plan: str
    documents: List[str]
    arxiv_papers: List[dict]  # store paper metadata
    analysis: str
    final_answer: str


# -----------------------------
# Retriever Agent
# -----------------------------
def retriever_agent(state: ResearchState) -> ResearchState:
    """
    Retrieves research paper abstracts from arXiv
    based on the user's research query.
    Stores both formatted documents and paper metadata.
    """

    query = state["query"]

    # arXiv API endpoint
    url = "http://export.arxiv.org/api/query"

    # Use the raw query directly (generalized)
    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": 5,
        "sortBy": "relevance",
        "sortOrder": "descending"
    }

    documents = []
    arxiv_papers = []

    try:
        response = requests.get(url, params=params, timeout=10)

        if response.status_code != 200:
            print(f"[WARN] arXiv API returned {response.status_code}. Skipping retrieval.")
            return {
                **state, 
                "documents": documents,
                "arxiv_papers": arxiv_papers
            }

        root = ET.fromstring(response.text)
        namespace = {"arxiv": "http://www.w3.org/2005/Atom"}

        for entry in root.findall("arxiv:entry", namespace):
            title_elem = entry.find("arxiv:title", namespace)
            summary_elem = entry.find("arxiv:summary", namespace)
            id_elem = entry.find("arxiv:id", namespace)
            
            if title_elem is not None and summary_elem is not None:
                title = title_elem.text.strip()
                summary = summary_elem.text.strip()
                paper_url = id_elem.text.strip() if id_elem is not None else ""

                # Format for documents (used by reasoner)
                documents.append(
                    f"Title: {title}\nAbstract: {summary}"
                )
                
                # Store metadata separately
                arxiv_papers.append({
                    "title": title,
                    "url": paper_url,
                    "abstract": summary
                })

    except requests.exceptions.RequestException as e:
        print("[WARN] arXiv API temporarily unavailable.")
        print(f"[INFO] {e}")

    return {
        **state,
        "documents": documents,
        "arxiv_papers": arxiv_papers
    }