
from workflow import incident_workflow

initial_state = {
    "employee_id": "EMP-1700",
    "location": "Chennai",
    "service": "Wi-Fi",
    "operating_system": "Windows",
    "symptom": "Wi-Fi not connecting",
    "attempted_step_numbers": [],
    "is_resolved": None
}

result = incident_workflow.invoke(initial_state)

print("\n========== LANGGRAPH WORKFLOW RESULT ==========")

print("Workflow route:", result.get("workflow_route"))

print("\nDecision engine result:")
print(result.get("decision_result"))
