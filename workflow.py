
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

from decision_engine import process_incident


# 1. Define the information passed through the workflow.
class IncidentState(TypedDict, total=False):
    employee_id: str
    location: str
    service: str
    operating_system: str
    symptom: str
    attempted_step_numbers: list[int]
    is_resolved: bool | None

    decision_result: dict[str, Any]
    workflow_route: str


# 2. Main node: reuse the existing decision engine.
def process_incident_node(state: IncidentState) -> dict:
    result = process_incident(
        employee_id=state.get("employee_id", ""),
        location=state.get("location", ""),
        service=state.get("service", ""),
        operating_system=state.get("operating_system", ""),
        symptom=state.get("symptom", ""),
        attempted_step_numbers=state.get("attempted_step_numbers"),
        is_resolved=state.get("is_resolved")
    )

    return {"decision_result": result}


# 3. Decide which path the workflow should follow.
def route_after_processing(state: IncidentState) -> str:
    result = state.get("decision_result", {})
    stage = result.get("stage")

    if stage == "input_validation":
        return "needs_information"

    if stage in [
        "outage_check",
        "incident_history",
        "troubleshooting_retrieval"
    ]:
        return "human_review"

    if not result.get("success", False):
        return "human_review"

    return "final_result"


# 4. Node for missing or invalid information.
def needs_information_node(state: IncidentState) -> dict:
    return {
        "workflow_route": "needs_information"
    }


# 5. Node for cases requiring human verification.
def human_review_node(state: IncidentState) -> dict:
    return {
        "workflow_route": "human_review"
    }


# 6. Node for normal completion.
def final_result_node(state: IncidentState) -> dict:
    return {
        "workflow_route": "final_result"
    }


# 7. Build the LangGraph workflow.
def build_workflow():
    graph = StateGraph(IncidentState)

    graph.add_node("process_incident", process_incident_node)
    graph.add_node("needs_information", needs_information_node)
    graph.add_node("human_review", human_review_node)
    graph.add_node("final_result", final_result_node)

    graph.add_edge(START, "process_incident")

    graph.add_conditional_edges(
        "process_incident",
        route_after_processing,
        {
            "needs_information": "needs_information",
            "human_review": "human_review",
            "final_result": "final_result"
        }
    )

    graph.add_edge("needs_information", END)
    graph.add_edge("human_review", END)
    graph.add_edge("final_result", END)

    return graph.compile()


# 8. Create the compiled workflow.
incident_workflow = build_workflow()
