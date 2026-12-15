
from llm_agent import explain_decision_result

sample_result = {
    "success": True,
    "stage": "outage_check",
    "message": "An active outage exists. Wait for the IT team update."
}

response = explain_decision_result(
    user_request="My office Wi-Fi is not connecting.",
    decision_result=sample_result
)

print("\n========== LLM RESPONSE ==========")
print(response)
