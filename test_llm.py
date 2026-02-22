from langchain_ollama import OllamaLLM

llm = OllamaLLM(model="mistral")

prompt = """
You are ALETHEIA, an autonomous research assistant.
Explain what you are in one sentence.
"""

response = llm.invoke(prompt)
print(response)
