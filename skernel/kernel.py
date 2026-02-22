import semantic_kernel as sk
from semantic_kernel.connectors.ai.ollama import OllamaChatCompletion

def initialize_kernel():
    kernel = sk.Kernel()

    ollama_service = OllamaChatCompletion(
        ai_model_id="gemma:2b"
    )

    kernel.add_service(ollama_service, "ollama-llm")

    return kernel
