from fastapi import FastAPI
from pydantic import BaseModel
from orchestrator.graph import langgraph_app
from fastapi.middleware.cors import CORSMiddleware
from utils.llm_hybrid import generate_response
from utils.conversation import build_contextualized_prompt, clean_llm_response
import json

app_api = FastAPI()

app_api.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    prompt: str
    mode: str | None = None
    is_research: bool = False
    conversation_history: list | None = None

@app_api.post("/query")
async def query(req: QueryRequest):
    print("\n" + "="*60)
    print("RECEIVED REQUEST:")
    print(f"   Prompt: {req.prompt}")
    print(f"   Mode: {req.mode}")
    print(f"   Is Research: {req.is_research}")
    print("="*60)

    # 🔹 CONVERSATIONAL PATH
    if not req.is_research:
        print("Using conversational mode")
        
        # Build contextualized prompt with conversation history
        contextualized_prompt = build_contextualized_prompt(
            req.prompt, 
            req.conversation_history
        )
        
        print(f"Context length: {len(contextualized_prompt)} chars")
        reply = generate_response(contextualized_prompt)
        
        # Clean the response to remove meta-commentary
        cleaned_reply = clean_llm_response(reply)
        
        print(f"Generated reply: {cleaned_reply[:100]}...")
        return {
            "type": "chat",
            "answer": cleaned_reply
        }

    # 🔹 RESEARCH PATH
    print(f"Using research mode: {req.mode}")
    
    state = {
        "query": req.prompt,
        "mode": req.mode or "research",
        "plan": "",
        "documents": [],
        "arxiv_papers": [],  # to display the title and abstract of the retrieved papers
        "analysis": "",
        "answer": "",
        "final_answer": ""
    }
    
    print(f"Invoking LangGraph with state:")
    print(f"   Query: {state['query']}")
    print(f"   Mode: {state['mode']}")

    try:
        # Run LangGraph in thread pool to avoid blocking
        import asyncio
        result = await asyncio.to_thread(langgraph_app.invoke, state)
        
        print("\n" + "="*60)
        print("LANGGRAPH RESULT:")
        print(json.dumps(result, indent=2, default=str))
        print("="*60)
        
        # Check what keys are in the result
        print(f"\nAvailable keys in result: {list(result.keys())}")
        
        # Try to get final_answer
        final_answer = result.get("final_answer", "")
        answer = result.get("answer", "")
        
        print(f"\nfinal_answer length: {len(final_answer)}")
        print(f"answer length: {len(answer)}")
        
        # Return whichever has content
        response_text = final_answer or answer or "No response generated"
        
        print(f"\nReturning: {response_text[:100]}...")
        
        return {
            "final_answer": response_text
        }
        
    except Exception as e:
        print(f"\nERROR in LangGraph execution:")
        print(f"   {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            "final_answer": f"Error during research: {str(e)}"
        }