# This file remembers which troubleshooting steps the employee has already completed.

# For example:
# - Step 1 – Completed
# - Step 2 – Completed
# - Step 3 – Pending
# The agent should not recommend Steps 1 and 2 again.


def create_attempt_tracker(steps):
    """
    Create a tracker for troubleshooting steps.
    Initially, every step is marked as pending.
    """

    if not isinstance(steps, list):
        return {
            "success": False,
            "message": "Steps must be provided as a list.",
            "attempts": []
        }

    attempts = []

    for step in steps:
        attempts.append({
            "step_number": step["step_number"],
            "instruction": step["instruction"],
            "status": "pending"
        })

    return {
        "success": True,
        "message": "Attempt tracker created successfully.",
        "attempts": attempts
    }


def update_attempt_status(attempts, step_number, status):
    """
    Update a troubleshooting step as completed or pending.
    """

    if status not in {"completed", "pending"}:
        return {
            "success": False,
            "message": "Status must be completed or pending."
        }

    for attempt in attempts:
        if attempt["step_number"] == step_number:
            attempt["status"] = status

            return {
                "success": True,
                "message": f"Step {step_number} updated to {status}."
            }

    return {
        "success": False,
        "message": "Step number not found."
    }


def get_attempt_summary(attempts):
    """
    Return the number of completed and pending steps.
    """

    completed = sum(
        1 for attempt in attempts
        if attempt["status"] == "completed"
    )

    pending = sum(
        1 for attempt in attempts
        if attempt["status"] == "pending"
    )

    return {
        "total_steps": len(attempts),
        "completed_steps": completed,
        "pending_steps": pending
    }

if __name__ == "__main__":

    sample_steps = [
        {"step_number": 1, "instruction": "Check printer power."},
        {"step_number": 2, "instruction": "Check printer connection."},
        {"step_number": 3, "instruction": "Check print queue."}
    ]

    tracker = create_attempt_tracker(sample_steps)

    update_attempt_status(
        tracker["attempts"], 1, "completed"
    )

    update_attempt_status(
        tracker["attempts"], 2, "completed"
    )

    print(get_attempt_summary(tracker["attempts"]))