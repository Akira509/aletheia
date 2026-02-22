from orchestrator.graph import app

initial_state = {
    "query": "Applications of multi-agent systems in healthcare research",
    "plan": "",
    "documents": [],
    "analysis": "",
    "answer": "",
    "final_answer": ""
}

result = app.invoke(initial_state)

print("\n RESEARCH PLAN \n")
print(result["plan"])

print("\n RETRIEVED DOCUMENTS \n")
for doc in result["documents"]:
    print(doc)
    print("\n" + "-"*80 + "\n")

print("\n SYNTHESIZED ANALYSIS \n")
print(result["analysis"])

print("\n WRITER OUTPUT (DRAFT ANSWER) \n")
print(result["answer"])

print("\n FINAL RESEARCH OUTPUT (REFINED) \n")
print(result["final_answer"])

