
from llm_agent import rewrite_symptom_query

original_symptom = "printer not working"

print("\n========== QUERY REWRITE TEST ==========")

print("Original symptom:", original_symptom)

rewritten_symptom = rewrite_symptom_query(original_symptom)

print("Rewritten symptom:", rewritten_symptom)
