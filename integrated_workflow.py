

# Incident input → Python decision engine → LangGraph routing → Groq explanation → Final result


from typing import TypedDict, Any
from langgraph.checkpoint.memory import MemorySaver

from langgraph.graph import StateGraph, START, END

from workflow import process_incident_node, route_after_processing
from llm_agent import explain_decision_result


# 1. Define the integrated workflow state.
class IntegratedIncidentState(TypedDict, total=False):
    employee_id: str
    location: str
    service: str
    operating_system: str
    symptom: str
    attempted_step_numbers: list[int]
    is_resolved: bool | None

    decision_result: dict[str, Any]
    workflow_route: str
    llm_explanation: str
    llm_error: str


# 2. Route nodes.
def needs_information_node(state: IntegratedIncidentState) -> dict:
    return {"workflow_route": "needs_information"}


def human_review_node(state: IntegratedIncidentState) -> dict:
    return {"workflow_route": "human_review"}


def final_result_node(state: IntegratedIncidentState) -> dict:
    return {"workflow_route": "final_result"}


# 3. Ask the LLM to explain the Python decision.
def explain_result_node(state: IntegratedIncidentState) -> dict:

    user_request = (
        f"Employee ID: {state.get('employee_id', 'Not provided')}\n"
        f"Location: {state.get('location', 'Not provided')}\n"
        f"Service: {state.get('service', 'Not provided')}\n"
        f"Operating System: "
        f"{state.get('operating_system', 'Not provided')}\n"
        f"Reported issue: {state.get('symptom', 'Not provided')}"
    )

    decision_result = state.get("decision_result", {})

    try:
        explanation = explain_decision_result(
            user_request,
            decision_result
        )

        return {"llm_explanation": explanation}

    except Exception as error:
        return {
            "llm_explanation": (
                "The Python decision engine completed its assessment. "
                "Please refer to the decision result below."
            ),
            "llm_error": str(error)
        }


# 4. Build the integrated LangGraph workflow.
def build_integrated_workflow():

    graph = StateGraph(IntegratedIncidentState)

    graph.add_node("process_incident", process_incident_node)
    graph.add_node("needs_information", needs_information_node)
    graph.add_node("human_review", human_review_node)
    graph.add_node("final_result", final_result_node)
    graph.add_node("explain_result", explain_result_node)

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

    graph.add_edge("needs_information", "explain_result")
    graph.add_edge("human_review", "explain_result")
    graph.add_edge("final_result", "explain_result")

    graph.add_edge("explain_result", END)

    memory = MemorySaver()

    return graph.compile(checkpointer=memory)
    # return graph.compile()


# 5. Compile the integrated workflow.
integrated_workflow = build_integrated_workflow()
