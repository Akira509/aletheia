# Conditional Execution -> full, research, quick, refine
from fastapi import APIRouter
from api.schemas import QueryRequest, QueryResponse
from orchestrator.graph import app

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
def run_query(payload: QueryRequest):

    base_state = {
        "query": payload.query,
        "plan": "",
        "documents": [],
        "analysis": "",
        "answer": "",
        "final_answer": ""
    }

    mode = payload.mode.lower()

    # FULL PIPELINE
    if mode == "full":
        result = app.invoke(base_state)

    # RESEARCH MODE (no reflection)
    elif mode == "research":
        result = app.invoke(base_state)
        result["final_answer"] = None

    # QUICK MODE (planner + writer)
    elif mode == "quick":
        result = app.invoke(base_state)
        result["analysis"] = None
        result["documents"] = None
        result["final_answer"] = None

    # REFINE ONLY
    elif mode == "refine":
        base_state["answer"] = payload.query
        result = app.invoke(base_state)

    else:
        return {"error": "Invalid mode"}

    return result
