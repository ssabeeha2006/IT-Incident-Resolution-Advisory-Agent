
from integrated_workflow import integrated_workflow


# initial_state = {
#     "employee_id": "EMP-1700",
#     "location": "Chennai",
#     "service": "Wi-Fi",
#     "operating_system": "Windows",
#     "symptom": "Wi-Fi not connecting",
#     "attempted_step_numbers": [],
#     "is_resolved": None
# }


initial_state = {
    "employee_id": "EMP-1701",
    "location": "Salem",
    "service": "Printer",
    "operating_system": "Windows",
    "symptom": "printer offline",
    "attempted_step_numbers": [],
    "is_resolved": None
}



# Each conversation must have its own thread ID.
config = {
    "configurable": {
        "thread_id": "integration-test-001"
    }
}


result = integrated_workflow.invoke(
    initial_state,
    config=config
)


print("\n========== INTEGRATED WORKFLOW RESULT ==========")

print("\nWorkflow route:")
print(result.get("workflow_route"))

print("\nPython decision engine result:")
print(result.get("decision_result"))

print("\nGroq LLM explanation:")
print(result.get("llm_explanation"))

if result.get("llm_error"):
    print("\nLLM error:")
    print(result.get("llm_error"))
