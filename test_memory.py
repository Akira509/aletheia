from skernel.memory.semantic_memory import SemanticMemory

memory = SemanticMemory()

memory.store("Multi-agent systems improve healthcare decision making.")
memory.store("Multi-agent systems improve healthcare decision making.")
memory.store("Multi-agent systems help in making highly advanced IoT appliances.")

result1 = memory.retrieve("healthcare decision systems")
result2 = memory.retrieve("highly advanced IoT-based systems")

for score, text in result1:
    print("Similarity:", round(score, 3))
    print("Text:", text)

for score, text in result2:
    print("Similarity:", round(score, 3))
    print("Text:", text)
