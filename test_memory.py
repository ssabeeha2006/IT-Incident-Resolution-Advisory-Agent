
from integrated_workflow import integrated_workflow


# Conversation 1
conversation_1 = {
    "configurable": {
        "thread_id": "incident-conversation-001"
    }
}


print("\n========== FIRST MESSAGE ==========")

# Employee ID is intentionally missing.
first_request = {
    "location": "Chennai",
    "service": "Wi-Fi",
    "operating_system": "Windows",
    "symptom": "Wi-Fi not connecting",
    "attempted_step_numbers": [],
    "is_resolved": None
}

first_result = integrated_workflow.invoke(
    first_request,
    config=conversation_1
)

print("Workflow route:", first_result.get("workflow_route"))
print("Decision result:", first_result.get("decision_result"))


print("\n========== FOLLOW-UP MESSAGE ==========")

# Provide only the missing Employee ID.
# The other information should be restored from conversation memory.
follow_up = {
    "employee_id": "EMP-1700"
}

second_result = integrated_workflow.invoke(
    follow_up,
    config=conversation_1
)

print("Workflow route:", second_result.get("workflow_route"))
print("Decision result:", second_result.get("decision_result"))


print("\n========== NEW CONVERSATION ==========")

# A different thread must not inherit Conversation 1's information.
conversation_2 = {
    "configurable": {
        "thread_id": "incident-conversation-002"
    }
}

new_request = {
    "employee_id": "EMP-2000"
}

new_result = integrated_workflow.invoke(
    new_request,
    config=conversation_2
)

print("Workflow route:", new_result.get("workflow_route"))
print("Decision result:", new_result.get("decision_result"))
