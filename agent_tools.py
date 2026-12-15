
import json

from langchain_core.tools import tool

from lookup_tools import (
    check_network_status as check_network_status_function,
    search_incident_history as search_incident_history_function,
    retrieve_troubleshooting_steps as retrieve_troubleshooting_steps_function,
)


@tool
def check_network_status(location: str, service: str) -> str:
    """Check recorded outage information for a location and IT service."""

    result = check_network_status_function(location, service)
    return json.dumps(result, indent=2, default=str)


@tool
def search_incident_history(
    location: str,
    service: str,
    operating_system: str,
    symptom: str
) -> str:
    """Search historical IT incidents matching the supplied issue details."""

    result = search_incident_history_function(
        location,
        service,
        operating_system,
        symptom
    )
    return json.dumps(result, indent=2, default=str)


@tool
def retrieve_troubleshooting_steps(
    service: str,
    operating_system: str,
    symptom: str
) -> str:
    """Retrieve relevant troubleshooting instructions from the knowledge base."""

    result = retrieve_troubleshooting_steps_function(
        service,
        operating_system,
        symptom
    )
    return json.dumps(result, indent=2, default=str)


def get_lookup_tools():
    """Return the read-only lookup tools available to the agent."""

    return [
        check_network_status,
        search_incident_history,
        retrieve_troubleshooting_steps
    ]
