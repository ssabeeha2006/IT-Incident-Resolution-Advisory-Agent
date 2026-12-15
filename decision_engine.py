
#  BRAIN

# Create decision_engine.py
# This will be the central brain of your project.

# It will coordinate:
# 1. Input validation.
# 2. Outage checking.
# 3. Incident history search.
# 4. Troubleshooting retrieval.
# 5. Attempt tracking.
# 6. Escalation evaluation.
# 7. Duplicate-safe ticket creation.
# 8. Final recommendation.


from lookup_tools import check_network_status #Now we'll connect decision_engine.py with the existing lookup_tools.py.
from lookup_tools import search_incident_history
from lookup_tools import retrieve_troubleshooting_steps
from attempt_tracker import (
    create_attempt_tracker,
    update_attempt_status,
    get_attempt_summary
)
from escalation_checker import check_escalation
from lookup_tools import create_ticket

# NEW: Evidence classification
# from evidence_retriever import classify_evidence
from evidence_retriever import retrieve_evidence


def validate_issue_details(
    employee_id,
    location,
    service,
    operating_system,
    symptom
):
    """
    Validate the required employee issue details.
    """

    required_fields = {
        "Employee ID": employee_id,
        "Location": location,
        "Service": service,
        "Operating System": operating_system,
        "Issue Description": symptom
    }

    missing_information = []

    for field_name, value in required_fields.items():
        if not isinstance(value, str) or not value.strip():
            missing_information.append(field_name)

    if missing_information:
        return {
            "success": False,
            "message": "Some required information is missing.",
            "missing_information": missing_information
        }

    supported_services = ["Wi-Fi", "Printer", "Email"]
    supported_os = ["Windows", "macOS"]

    if service.strip().casefold() not in [
        item.casefold() for item in supported_services
    ]:
        return {
            "success": False,
            "message": "Unsupported service.",
            "missing_information": []
        }

    if operating_system.strip().casefold() not in [
        item.casefold() for item in supported_os
    ]:
        return {
            "success": False,
            "message": "Unsupported operating system.",
            "missing_information": []
        }

    return {
        "success": True,
        "message": "All required information is valid.",
        "missing_information": []
    }





# The function check_outage_before_troubleshooting(location, service) checks whether an IT outage exists before the agent starts individual troubleshooting. :
# Think of this function as a security gate.
# - First, check whether the problem is already known to IT.
# - If an active outage exists, don't waste the employee's time with individual troubleshooting.
# - Otherwise, continue to the next stage.


def check_outage_before_troubleshooting(location, service):
    """
    Check outage status before individual troubleshooting.
    """

    outage_result = check_network_status(location, service)

    if not outage_result["success"]:
        return {
            "success": False,
            "continue_troubleshooting": False,
            "message": "Outage information could not be verified.",
            "outage_details": outage_result
        }

    status = outage_result["status"]

    if status == "active":
        return {
            "success": True,
            "continue_troubleshooting": False,
            "message": "An active outage exists. Wait for the IT team update.",
            "outage_details": outage_result
        }

    if status == "monitoring":
        return {
            "success": True,
            "continue_troubleshooting": False,
            "message": "An outage is under monitoring. Verify with IT support.",
            "outage_details": outage_result
        }

    if status == "unknown":
        return {
            "success": True,
            "continue_troubleshooting": False,
            "message": "Outage status is unknown. Human verification is required.",
            "outage_details": outage_result
        }

    return {
        "success": True,
        "continue_troubleshooting": True,
        "message": "No active outage is recorded. Individual troubleshooting may proceed.",
        "outage_details": outage_result
    }


# get_incident_history() searches previous IT incidents to find whether similar problems have occurred before.

def get_incident_history(location, service, operating_system, symptom):
    """
    Retrieve relevant historical incidents.
    """

    result = search_incident_history(
        location,
        service,
        operating_system,
        symptom
    )

    if not result["success"]:
        return {
            "success": False,
            "message": result["message"],
            "incident_records": []
        }

    return {
        "success": True,
        "message": result["message"],
        "incident_records": result["records"]
    }



# What we have completed in decision_engine.py
# 1. validate_issue_details() – validates employee issue details.
# 2. check_outage_before_troubleshooting() – checks outage status before individual troubleshooting.
# 3. get_incident_history() – retrieves historical incidents.




# get_troubleshooting_guidance(service, operating_system, symptom) will get the correct troubleshooting instructions from your PDF guide based on the employee's issue.


def get_troubleshooting_guidance(service, operating_system, symptom):
    """
    Retrieve and classify troubleshooting evidence.
    Allows at most one meaning-preserving query rewrite.
    """

    result = retrieve_evidence(
        service,
        operating_system,
        symptom
    )

    return {
        "success": result.get("success", False),
        "message": result.get("message", ""),
        "classification": result.get("classification"),
        "reason": result.get("reason"),
        "troubleshooting_steps": result.get("steps", []),
        "source": result.get("source"),
        "original_query": result.get("original_query"),
        "final_query": result.get("final_query"),
        "rewrite_used": result.get("rewrite_used", False)
    }



# filter_completed_steps().
# What will it do?
# Your agent retrieves five troubleshooting steps from the PDF. But suppose the employee has already completed steps 1 and 2.

# The agent should not ask the employee to repeat them.

# This function will filter out completed steps and return only the remaining steps.


# Where does this function fit?
# It will connect two existing files:
# - attempt_tracker.py — tracks completed and pending steps.
# - decision_engine.py — decides which steps should be provided next.





def filter_completed_steps(attempts):
    """
    Return only troubleshooting steps that are still pending.
    """

    pending_steps = [
        attempt
        for attempt in attempts
        if attempt["status"] == "pending"
    ]

    return {
        "success": True,
        "message": "Filtered pending troubleshooting steps.",
        "pending_steps": pending_steps,
        "completed_count": sum(
            1 for attempt in attempts
            if attempt["status"] == "completed"
        ),
        "pending_count": len(pending_steps)
    }


# create_troubleshooting_tracker() will create a tracking system for all the troubleshooting instructions retrieved from your PDF.

def create_troubleshooting_tracker(troubleshooting_steps):
    """
    Create a tracker for retrieved troubleshooting steps.
    """

    result = create_attempt_tracker(troubleshooting_steps)

    if not result["success"]:
        return {
            "success": False,
            "message": result["message"],
            "attempts": []
        }

    return {
        "success": True,
        "message": "Troubleshooting tracker created successfully.",
        "attempts": result["attempts"]
    }


# What we have built so far
# Your decision_engine.py now coordinates these functions:
# 1. validate_issue_details() – validates employee information.
# 2. check_outage_before_troubleshooting() – checks outage status.
# 3. get_incident_history() – searches historical incidents.
# 4. get_troubleshooting_guidance() – retrieves instructions from the PDF.
# 5. create_troubleshooting_tracker() – creates a tracker.
# 6. filter_completed_steps() – filters completed steps.




# update_troubleshooting_step()
# We need a function that allows the agent to update a step's status when the employee confirms that they have completed it.

# The function updates:
# pending → completed

def update_troubleshooting_step(attempts, step_number, status):
    """
    Update the status of a troubleshooting step.
    """

    result = update_attempt_status(
        attempts,
        step_number,
        status
    )

    return result


# It will calculate the employee's troubleshooting progress using the existing get_attempt_summary() function from attempt_tracker.py.

# For example, your previous test has:
# - Total steps: 5
# - Completed: 3
# - Pending: 2
# The function will return these counts and the completion percentage.


def get_troubleshooting_progress(attempts):
    """
    Get a summary of troubleshooting progress.
    """

    summary = get_attempt_summary(attempts)

    total_steps = summary["total_steps"]
    completed_steps = summary["completed_steps"]
    pending_steps = summary["pending_steps"]

    if total_steps == 0:
        progress_percentage = 0
    else:
        progress_percentage = round(
            (completed_steps / total_steps) * 100,
            2
        )

    return {
        "success": True,
        "total_steps": total_steps,
        "completed_steps": completed_steps,
        "pending_steps": pending_steps,
        "progress_percentage": progress_percentage
    }


# check_issue_resolution() in decision_engine.py.
# 1. What will it do?
# After the employee tries the troubleshooting steps, the agent needs to ask:

# "Is your issue resolved?"

# This function will receive the employee's answer and determine what should happen next.


def check_issue_resolution(is_resolved):

    if not isinstance(is_resolved, bool):
        return {
            "success": False,
            "message": "Resolution status must be True or False."
        }

    if is_resolved:
        return {
            "success": True,
            "resolved": True,
            "continue_troubleshooting": False,
            "escalation_required": False,
            "message": "Issue resolved successfully. No further action required."
        }

    return {
        "success": True,
        "resolved": False,
        "continue_troubleshooting": False,
        "escalation_required": True,
        "message": "Issue remains unresolved. Evaluate escalation rules."
    }


# evaluate_escalation()
# Now we need to connect decision_engine.py with your existing escalation_checker.py.

# What will it do?

# When an employee says the issue is unresolved, this function will:
# 1. Receive the service and symptom.
# 2. Count completed troubleshooting attempts.
# 3. Check escalation_rules.json.
# 4. Determine whether the escalation threshold is reached.
# 5. Return the escalation decision and priority.

def evaluate_escalation(service, symptom, completed_attempts):
    """
    Evaluate whether the issue requires escalation.
    """

    result = check_escalation(
        service,
        symptom,
        completed_attempts
    )

    if not result["success"]:
        return {
            "success": False,
            "message": result["message"],
            "escalation_required": False
        }

    return {
        "success": True,
        "message": result["message"],
        "service": result["service"],
        "matched_keywords": result["matched_keywords"],
        "completed_attempts": result["completed_attempts"],
        "escalate_after_attempts": result["escalate_after_attempts"],
        "priority": result["default_priority"],
        "escalation_required": result["escalation_required"],
        "rule_status": result["rule_status"]
    }


# handle_ticket_creation() is responsible for deciding whether to create a support ticket and then creating it when necessary.

def handle_ticket_creation(
    employee_id,
    location,
    issue,
    escalation_result
):
    """
    Create a support ticket only when escalation is required.
    """

    if not escalation_result["success"]:
        return {
            "success": False,
            "created": False,
            "message": "Cannot create ticket because escalation evaluation failed."
        }

    if not escalation_result["escalation_required"]:
        return {
            "success": True,
            "created": False,
            "message": "Escalation is not required. No ticket created."
        }

    priority = escalation_result["priority"]

    result = create_ticket(
        employee_id,
        location,
        issue,
        priority
    )

    return result


# we'll connect your ticket creation function to decision_engine.py.

# create_ticket(employee_id, location, issue, priority)
# It creates a support ticket and checks tickets.csv for possible duplicates.
#     The agent should check whether escalation is required before attempting ticket creation. If a possible duplicate exists, it must not create another ticket.



# What will it do?
# It will decide whether a support ticket should be created based on the escalation result.

# There are three possible situations:
# 1. Escalation not required: No ticket is created.
# 2. Escalation required: Call create_ticket() from lookup_tools.py.
# 3. Possible duplicate found: Do not create another ticket; return the existing ticket information.


# What will it do?
# It will decide whether a support ticket should be created based on the escalation result.

# There are three possible situations:
# 1. Escalation not required: No ticket is created.
# 2. Escalation required: Call create_ticket() from lookup_tools.py.
# 3. Possible duplicate found: Do not create another ticket; return the existing ticket information.












def process_incident(
    employee_id,
    location,
    service,
    operating_system,
    symptom,
    attempted_step_numbers=None,
    is_resolved=None
):
    # STEP 1: Validate input
    validation_result = validate_issue_details(
        employee_id, location, service, operating_system, symptom
    )

    if not validation_result["success"]:
        return {
            "success": False,
            "stage": "input_validation",
            "message": validation_result["message"],
            "missing_information": validation_result["missing_information"]
        }

    # STEP 2: Check outage
    outage_result = check_outage_before_troubleshooting(location, service)

    if not outage_result["success"] or not outage_result["continue_troubleshooting"]:
        return {
            "success": outage_result["success"],
            "stage": "outage_check",
            "message": outage_result["message"],
            "outage_details": outage_result
        }

    # STEP 3: Search incident history
    history_result = get_incident_history(
        location, service, operating_system, symptom
    )

    if not history_result["success"]:
        return {
            "success": False,
            "stage": "incident_history",
            "message": history_result["message"]
        }

    incident_records = history_result.get("incident_records", [])

    # STEP 4: Retrieve troubleshooting instructions
    guidance_result = get_troubleshooting_guidance(
        service, operating_system, symptom
    )

    if not guidance_result["success"]:
        return {
            "success": False,
            "stage": "troubleshooting_retrieval",
            "message": guidance_result["message"],
            "incident_records": incident_records
        }

    # STEP 4A: Verify evidence relevance before using instructions
    # Only Relevant evidence is allowed to provide troubleshooting steps.

    evidence_classification = guidance_result.get("classification")

    if evidence_classification != "Relevant":
        return {
            "success": False,
            "stage": "evidence_review",
            "message": (
                "Relevant troubleshooting evidence is unavailable. "
                "Human IT review is required."
            ),
            "evidence": {
                "classification": evidence_classification,
                "reason": guidance_result.get("reason"),
                "source": guidance_result.get("source")
            },
            "incident_records": incident_records,
            "human_review_required": True
        }

    troubleshooting_steps = guidance_result.get(
        "troubleshooting_steps", []
    )

    if not troubleshooting_steps:
        return {
            "success": False,
            "stage": "evidence_review",
            "message": "No relevant troubleshooting steps are available.",
            "evidence": {
                "classification": evidence_classification,
                "reason": guidance_result.get("reason"),
                "source": guidance_result.get("source")
            },
            "human_review_required": True
        }

    # STEP 5: Initialize attempt tracker
    tracker_result = create_troubleshooting_tracker(troubleshooting_steps)

    if not tracker_result["success"]:
        return {
            "success": False,
            "stage": "attempt_tracking",
            "message": tracker_result["message"]
        }

    attempts = tracker_result["attempts"]

    # STEP 6: Mark previously completed steps
    if attempted_step_numbers is None:
        attempted_step_numbers = []

    for step_number in attempted_step_numbers:
        update_troubleshooting_step(attempts, step_number, "completed")

    remaining_steps = filter_completed_steps(attempts)
    progress = get_troubleshooting_progress(attempts)

    # STEP 7: Wait for resolution confirmation
    if is_resolved is None:
        return {
            "success": True,
            "stage": "troubleshooting_ready",
            "message": "Troubleshooting instructions are ready. Awaiting employee confirmation.",
            "outage_details": outage_result,
            "incident_records": incident_records,
            "troubleshooting_steps": troubleshooting_steps,
            "attempts": attempts,
            "remaining_steps": remaining_steps,
            "progress": progress,

            # Evidence details for the LLM and final response
            "evidence": {
                "classification": guidance_result["classification"],
                "reason": guidance_result["reason"],
                "source": guidance_result["source"]
            }
        }

    resolution_result = check_issue_resolution(is_resolved)

    if not resolution_result["success"]:
        return resolution_result

    # STEP 8: If resolved, stop without creating a ticket
    if is_resolved:
        return {
            "success": True,
            "stage": "resolved",
            "message": "Issue resolved. No escalation or ticket creation required.",
            "incident_records": incident_records,
            "progress": progress,
            "evidence": {
                "classification": guidance_result["classification"],
                "reason": guidance_result["reason"],
                "source": guidance_result["source"]
            },
            "ticket_result": None
        }

    # STEP 9: Evaluate escalation
    escalation_result = evaluate_escalation(
        service,
        symptom,
        progress["completed_steps"]
    )

    if not escalation_result["success"]:
        return {
            "success": False,
            "stage": "escalation",
            "message": escalation_result["message"]
        }

    # STEP 10: Create ticket only when escalation is required
    ticket_result = handle_ticket_creation(
        employee_id,
        location,
        f"{symptom} - {operating_system}",
        escalation_result
    )

    return {
        "success": True,
        "stage": "escalation_complete",
        "message": "Issue remains unresolved. Escalation evaluation completed.",
        "incident_records": incident_records,
        "progress": progress,
        "evidence": {
            "classification": guidance_result["classification"],
            "reason": guidance_result["reason"],
            "source": guidance_result["source"]
        },
        "escalation_result": escalation_result,
        "ticket_result": ticket_result,
        "human_review_required": escalation_result["escalation_required"]
    }








if __name__ == "__main__":

    print("\n========== END-TO-END WORKFLOW TEST ==========")

    result = process_incident(
        employee_id="EMP-1700",
        location="Pune",
        service="Printer",
        operating_system="Windows",
        symptom="printer offline",
        attempted_step_numbers=[1, 2],
        is_resolved=False
    )

    print("\n========== FINAL RESULT ==========")
    print(result)
