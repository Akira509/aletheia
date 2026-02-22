# Using semantic memory -> took about 9-10 mins to respond for the reflect mode. To save time -> used gemma model of gemini

# import asyncio
# from skernel.kernel import initialize_kernel
# from skernel.memory.semantic_memory import SemanticMemory

# kernel = initialize_kernel()
# memory = SemanticMemory()

# def extract_text(result) -> str:
#     """
#     Safely extract text from Semantic Kernel outputs.
#     Handles FunctionResult, ChatMessageContent, lists, and str.
#     """
#     # Case 1: FunctionResult
#     if hasattr(result, "value"):
#         result = result.value

#     # Case 2: List of messages
#     if isinstance(result, list):
#         result = result[0]

#     # Case 3: ChatMessageContent
#     if hasattr(result, "content"):
#         return result.content

#     # Case 4: Plain string
#     return str(result)


# async def reflector_agent_async(state):
#     """
#     Async version of reflection agent.
#     Refines the writer output using past memory and reasoning.
#     """
#     draft_answer = state["answer"]

#     # ---- Retrieve relevant past knowledge ----
#     memories = memory.retrieve(state["query"], top_k=2)

#     if memories:
#         memory_context = "\n".join(
#             [f"- {text} (score={round(score, 2)})" for score, text in memories]
#         )
#     else:
#         memory_context = "No relevant past knowledge found."

#     # ---- Semantic Kernel prompt ----
#     prompt = f"""
# You are a Reflection Agent for an autonomous research assistant.

# DRAFT ANSWER:
# {draft_answer}

# RELEVANT PAST KNOWLEDGE:
# {memory_context}

# TASK:
# 1. Identify missing aspects or weak reasoning.
# 2. Improve clarity, depth, and academic tone.
# 3. Avoid repetition.
# 4. Produce a refined, high-quality research response.

# Do NOT include memory references, scores, or past knowledge labels in the final answer.
# Return ONLY the improved answer.
# """

#     try:
#         # Use await directly (we're already in async context)
#         result = await kernel.invoke_prompt(prompt)
#         refined_answer = extract_text(result)
#         memory.store(refined_answer)
        
#         return {
#             **state,
#             "final_answer": refined_answer
#         }
#     except Exception as e:
#         print(f"Reflector error: {e}")
#         # Fallback to the draft answer if reflection fails
#         return {
#             **state,
#             "final_answer": draft_answer
#         }


# def reflector_agent(state):
#     """
#     Sync wrapper for reflector agent.
#     Runs the async function in a new event loop.
#     """
#     try:
#         # Check if there's already a running loop
#         try:
#             loop = asyncio.get_running_loop()
#             # If we're in an existing loop, create a new thread
#             import concurrent.futures
#             with concurrent.futures.ThreadPoolExecutor() as executor:
#                 future = executor.submit(asyncio.run, reflector_agent_async(state))
#                 return future.result(timeout=120)  # 2 minute timeout
#         except RuntimeError:
#             # No running loop, safe to use asyncio.run
#             return asyncio.run(reflector_agent_async(state))
#     except concurrent.futures.TimeoutError:
#         print("Reflector timeout - returning draft answer")
#         return {
#             **state,
#             "final_answer": state.get("answer", "Reflection timed out.")
#         }
#     except Exception as e:
#         print(f"  Critical reflector error: {e}")
#         # Ultimate fallback
#         return {
#             **state,
#             "final_answer": state.get("answer", "Error occurred during reflection.")
#         }



from utils.llm_hybrid import generate_response


def reflector_agent(state):
    """
    Enhanced reflection agent that significantly improves the draft.
    Refines the writer output for publication-quality research.
    """
    draft_answer = state["answer"]
    query = state["query"]

    prompt = f"""
You are an expert academic editor reviewing a research paper on: {query}

DRAFT ANSWER:
{draft_answer}

Your task is to transform this draft into a publication-quality research overview by:

1. **Restructuring** - Reorganize content for better logical flow
2. **Deepening Analysis** - Add more nuanced insights and critical perspectives
3. **Academic Rigor** - Strengthen scholarly language and precision
4. **Gap Identification** - Explicitly highlight what's missing in current research
5. **Future Directions** - Add forward-looking statements about research trajectories
6. **Synthesis** - Better integrate different themes and concepts
7. **Clarity** - Simplify complex sentences while maintaining academic tone

IMPORTANT GUIDELINES:
- Significantly transform the content, don't just polish it
- Add transitional phrases that improve flow
- Include more specific technical terminology where appropriate
- Strengthen argumentation and evidence presentation
- Make it sound like it's from a top-tier academic journal
- Do NOT write meta-text like "Here is the improved version"
- Begin directly with the refined content

Write the enhanced version now:
"""

    try:
        refined_answer = generate_response(prompt)
        
        # Clean up any meta-phrases
        meta_phrases = [
            "Here is the improved version",
            "Here is the refined answer",
            "Here is the enhanced version",
            "I have improved",
            "The improved version",
            "The refined version",
        ]
        
        cleaned_answer = refined_answer
        for phrase in meta_phrases:
            if cleaned_answer.strip().startswith(phrase):
                parts = cleaned_answer.split('\n', 1)
                if len(parts) > 1:
                    cleaned_answer = parts[1].strip()
        
        return {
            **state,
            "final_answer": cleaned_answer
        }
    except Exception as e:
        print(f"Reflector error: {e}")
        return {
            **state,
            "final_answer": draft_answer
        }