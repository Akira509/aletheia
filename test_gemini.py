#!/usr/bin/env python3
"""
Quick script to test your Gemini API configuration
Run: python test_gemini.py
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

print("Testing Gemini API Configuration...\n")

# Check API key
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("GEMINI_API_KEY not found in .env file!")
    exit(1)

print(f"API Key found: {api_key[:10]}...{api_key[-5:]}\n")

# Configure
genai.configure(api_key=api_key)

# List available models
print("Available models:")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"  - {m.name}")
except Exception as e:
    print(f"Could not list models: {e}\n")

# Test model names
test_models = [
    "gemini-pro",
    "gemini-1.5-flash", 
    "gemini-1.5-pro",
    "gemma-3-4b-it",
]

print("\nTesting models:\n")

for model_name in test_models:
    try:
        print(f"Testing: {model_name}...")
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(
            "Say 'Hello' in one word only",
            request_options={"timeout": 10}
        )
        print(f"{model_name}: {response.text.strip()}")
    except Exception as e:
        print(f"{model_name}: {type(e).__name__}: {str(e)[:100]}")

print("\nTest complete!")
print("\nRecommendation: Use the model that responded successfully")