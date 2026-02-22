# utils/llm_hybrid.py
import os
import google.generativeai as genai
from dotenv import load_dotenv
import time

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Simple model without system_instruction
model = genai.GenerativeModel(
    "gemma-3-4b-it",
    generation_config={
        "temperature": 0.6,
        "max_output_tokens": 1024
    }
)

def generate_response(prompt: str) -> str:
    """
    Generate a response from Gemini, with instructions embedded in the prompt.
    """
    try:
        start = time.time()

        # Embed instructions directly in the prompt
        enhanced_prompt = f"""You are ALETHEIA, a helpful research assistant.

IMPORTANT: Respond directly to the user without any meta-commentary, labels, or thinking markers. Just provide the actual answer they need.

User message: {prompt}

Your response:"""

        response = model.generate_content(
            enhanced_prompt,
            request_options={
                "timeout": 15 
            }
        )

        elapsed = time.time() - start
        print(f"LLM response time: {elapsed:.2f}s")
        
        return response.text

    except Exception as e:
        print(f"LLM failed: {type(e).__name__}: {e}")
        return (
            "I'm having trouble responding right now. "
            "Please try again in a moment."
        )