
import evidence_retriever


def simulate_rewrite_failure(symptom):
    raise RuntimeError("Simulated Groq API failure")


# Replace the rewrite function temporarily for this test.
evidence_retriever.rewrite_symptom_query = simulate_rewrite_failure


result = evidence_retriever.retrieve_evidence(
    service="Printer",
    operating_system="Windows",
    symptom="computer screen is flickering"
)

print("\n========== REWRITE FAILURE TEST ==========")

print("Success:", result["success"])
print("Original classification:", result["original_classification"])
print("Final classification:", result["classification"])
print("Rewrite used:", result["rewrite_used"])
print("Troubleshooting steps:", result["steps"])
print("Rewrite error:", result.get("rewrite_error"))

