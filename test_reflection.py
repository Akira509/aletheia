from agents.reflector import reflector_agent   # reflector is the file name and reflector_agent is the class name

reflection_agent = reflector_agent()

query = "Applications of multi-agent systems in healthcare"
draft = "Multi-agent systems are used in healthcare for decision making."

final_answer = reflection_agent.reflect(query, draft)

print("\nREFINED ANSWER:\n")
print(final_answer)
