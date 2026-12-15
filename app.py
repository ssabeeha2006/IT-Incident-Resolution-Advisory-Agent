
import streamlit as st
from decision_engine import process_incident


# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="IT Incident Resolution Agent",
    page_icon="💻",
    layout="wide"
)

st.title("IT Incident Resolution Advisory Agent")

st.write(
    "Report your IT issue and receive troubleshooting guidance "
    "based on available outage records, historical incidents, "
    "and troubleshooting documentation."
)

st.divider()


# -----------------------------------------
# SESSION STATE INITIALIZATION
# -----------------------------------------

if "incident_result" not in st.session_state:
    st.session_state.incident_result = None

if "incident_inputs" not in st.session_state:
    st.session_state.incident_inputs = None

if "completed_steps" not in st.session_state:
    st.session_state.completed_steps = []

if "incident_number" not in st.session_state:
    st.session_state.incident_number = 0


# -----------------------------------------
# HELPER FUNCTION: DISPLAY INCIDENT RESULT
# -----------------------------------------

def display_incident_result(result):

    st.divider()

    st.header("Incident Analysis Result")

    if result.get("success"):

        st.success(
            result.get("message", "Analysis completed.")
        )

    else:

        st.error(
            result.get("message", "Analysis failed.")
        )

    stage = result.get("stage", "Unknown")

    st.write("**Workflow Stage:**", stage)


    # -----------------------------------------
    # UNDERSTAND WHAT HAPPENED
    # -----------------------------------------

    st.subheader("Understand What Happened")

    if stage == "input_validation":

        st.write(
            "The agent checked the submitted information "
            "and found missing or invalid details."
        )

        missing = result.get("missing_information", [])

        if missing:

            st.write(
                "**Missing Information:**",
                ", ".join(missing)
            )

    elif stage == "outage_check":

        st.write(
            "1. The agent checked the available outage records."
        )

        st.write(
            "2. It found an outage condition that requires attention."
        )

        st.write(
            "3. Individual troubleshooting was stopped."
        )

        st.write(
            "4. The employee should wait for an IT team update."
        )

    elif stage == "troubleshooting_ready":

        st.write(
            "1. The agent checked the available outage records."
        )

        st.write(
            "2. It searched for similar historical incidents."
        )

        st.write(
            "3. It retrieved troubleshooting instructions."
        )

        st.write(
            "4. It checked previously completed troubleshooting steps."
        )

        st.write(
            "5. It is waiting for the employee to try the instructions "
            "and confirm the result."
        )

    elif stage == "resolved":

        st.write(
            "1. The agent checked the incident information."
        )

        st.write(
            "2. The employee confirmed that the issue is resolved."
        )

        st.write(
            "3. No escalation or new support ticket was required."
        )

    elif stage == "escalation_complete":

        st.write(
            "1. The agent checked the available outage records."
        )

        st.write(
            "2. It searched similar historical incidents."
        )

        st.write(
            "3. It evaluated the completed troubleshooting steps."
        )

        escalation = result.get("escalation_result") or {}

        if escalation.get("escalation_required"):

            st.write(
                "4. The configured escalation condition was reached."
            )

            st.write(
                "5. The agent checked for an existing ticket "
                "before creating a new one."
            )

            st.write(
                "6. Human IT support review is required."
            )

        else:

            st.write(
                "4. The escalation condition was not reached."
            )

            st.write(
                "5. No support ticket was required."
            )

    else:

        st.write(
            "The workflow stopped at the stage shown above. "
            "Review the result message for more information."
        )


    # -----------------------------------------
    # OUTAGE INFORMATION
    # -----------------------------------------

    if "outage_details" in result:

        st.divider()

        st.subheader("Outage Information")

        outage = result.get("outage_details") or {}

        recorded_outage = outage.get("outage_details") or {}

        status = (
            recorded_outage.get("status")
            or outage.get("status")
        )

        if status is None and outage.get("records"):

            status = outage["records"][0].get("status")

        st.write("**Status:**", status or "Unknown")

        if status == "no_matching_record":

            outage_message = recorded_outage.get(
                "message",
                "No matching outage record was found. "
                "Service health is not confirmed."
            )

        else:

            outage_message = (
                recorded_outage.get("message")
                or outage.get("message")
                or "No message available."
            )

        st.write("**Message:**", outage_message)

        records = (
            recorded_outage.get("records")
            or outage.get("records", [])
        )

        if records:

            for record in records:

                st.write(
                    "**Outage Reference:**",
                    record.get("outage_ref", "Unavailable")
                )

                st.write(
                    "**Location:**",
                    record.get("location", "Unavailable")
                )

                st.write(
                    "**Service:**",
                    record.get("service", "Unavailable")
                )

                st.write(
                    "**Last Updated:**",
                    record.get("last_updated", "Unavailable")
                )

                st.write(
                    "**Update:**",
                    record.get("update_text", "Unavailable")
                )


    # -----------------------------------------
    # HISTORICAL INCIDENTS
    # -----------------------------------------

    if "incident_records" in result:

        st.divider()

        st.subheader("Similar Historical Incidents")

        records = result.get("incident_records") or []

        if records:

            for record in records:

                with st.expander(
                    f"Incident: {record.get('incident_ref', 'Unknown')}"
                ):

                    st.write("**Location:**", record.get("location"))

                    st.write("**Service:**", record.get("service"))

                    st.write(
                        "**Operating System:**",
                        record.get("operating_system")
                    )

                    st.write("**Symptom:**", record.get("symptom"))

                    st.write(
                        "**Resolution Summary:**",
                        record.get("resolution_summary")
                    )

                    st.write("**Status:**", record.get("status"))

                    st.write(
                        "**Relevance Score:**",
                        record.get("relevance_score")
                    )

                    st.write(
                        "**Source File:**",
                        record.get("source_file")
                    )

                    st.write(
                        "**Source Reference:**",
                        record.get("source_ref")
                    )

        else:

            st.info("No similar historical incidents were found.")


    # -----------------------------------------
    # TROUBLESHOOTING INSTRUCTIONS
    # -----------------------------------------

    if "troubleshooting_steps" in result:

        st.divider()

        st.subheader("Troubleshooting Instructions")

        for step in result.get("troubleshooting_steps", []):

            st.write(
                f"**Step {step['step_number']}:** "
                f"{step['instruction']}"
            )


    # -----------------------------------------
    # ATTEMPT TRACKING
    # -----------------------------------------

    if "attempts" in result:

        st.divider()

        st.subheader("Attempt Tracking")

        for attempt in result.get("attempts", []):

            st.write(
                f"Step {attempt['step_number']} - "
                f"{attempt['status'].upper()}"
            )


    # -----------------------------------------
    # TROUBLESHOOTING PROGRESS
    # -----------------------------------------

    if "progress" in result:

        progress = result["progress"]

        st.divider()

        st.subheader("Troubleshooting Progress")

        percentage = progress.get("progress_percentage", 0)

        st.progress(int(percentage))

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Steps",
            progress.get("total_steps", 0)
        )

        col2.metric(
            "Completed",
            progress.get("completed_steps", 0)
        )

        col3.metric(
            "Pending",
            progress.get("pending_steps", 0)
        )


    # -----------------------------------------
    # ESCALATION RESULT
    # -----------------------------------------

    if "escalation_result" in result:

        st.divider()

        st.subheader("Escalation Result")

        escalation = result.get("escalation_result") or {}

        if escalation.get("escalation_required"):

            st.warning("Escalation condition reached.")

        else:

            st.info("Escalation condition not reached.")

        st.write(
            "**Matched Keywords:**",
            ", ".join(escalation.get("matched_keywords", []))
        )

        st.write(
            "**Completed Steps Counted:**",
            escalation.get("completed_attempts")
        )

        st.write(
            "**Configured Threshold:**",
            escalation.get("escalate_after_attempts")
        )

        st.write(
            "**Priority:**",
            escalation.get("priority")
        )

        st.write(
            "**Rule Status:**",
            escalation.get("rule_status")
        )


    # -----------------------------------------
    # SUPPORT TICKET
    # -----------------------------------------

    if "ticket_result" in result:

        st.divider()

        st.subheader("Support Ticket")

        ticket = result.get("ticket_result")

        if ticket is None:

            st.success(
                "No support ticket was required because the issue is resolved."
            )

        elif ticket.get("created"):

            st.success("Support ticket created successfully.")

            st.metric(
                "Ticket ID",
                ticket.get("ticket_id", "Unavailable")
            )

        elif ticket.get("duplicate"):

            st.warning(
                "A possible duplicate ticket already exists."
            )

            st.write(
                "**Existing Ticket ID:**",
                ticket.get("ticket_id", "Unavailable")
            )

        else:

            st.info(
                ticket.get("message", "No support ticket was created.")
            )

        if ticket is not None and ticket.get("ticket"):

            ticket_details = ticket["ticket"]

            st.write(
                "**Employee ID:**",
                ticket_details.get("employee_id")
            )

            st.write(
                "**Location:**",
                ticket_details.get("location")
            )

            st.write(
                "**Issue:**",
                ticket_details.get("issue")
            )

            st.write(
                "**Priority:**",
                ticket_details.get("priority")
            )

            st.write(
                "**Created At:**",
                ticket_details.get("created_at")
            )


    # -----------------------------------------
    # HUMAN REVIEW
    # -----------------------------------------

    if result.get("human_review_required"):

        st.divider()

        st.warning(
            "Human IT support review is required. "
            "The agent provides recommendations and does not "
            "perform the actual resolution."
        )

    elif stage == "resolved":

        st.success(
            "The issue was reported as resolved. "
            "No escalation was requested by this workflow."
        )


# -----------------------------------------
# STAGE 1: EMPLOYEE ISSUE INPUT
# -----------------------------------------

st.subheader("Stage 1: Employee Issue Details")

with st.form("incident_form"):

    employee_id = st.text_input("Employee ID")

    location = st.text_input("Location")

    service = st.selectbox(
        "Affected Service",
        ["Wi-Fi", "Printer", "Email"]
    )

    operating_system = st.selectbox(
        "Operating System",
        ["Windows", "macOS"]
    )

    symptom = st.text_area(
        "Describe your issue",
        placeholder="Example: printer offline"
    )

    attempted_steps = st.text_input(
        "Previously completed step numbers",
        placeholder="Example: 1,2"
    )

    st.caption(
        "Enter step numbers only if you have already completed "
        "those troubleshooting steps."
    )

    submitted = st.form_submit_button(
        "Analyze Incident",
        use_container_width=True
    )


# -----------------------------------------
# PROCESS THE FIRST SUBMISSION
# -----------------------------------------

if submitted:

    # Validate previously completed step numbers.

    if not attempted_steps.strip():

        attempted_step_numbers = []

    else:

        try:

            attempted_step_numbers = [
                int(number.strip())
                for number in attempted_steps.split(",")
            ]

            if any(number <= 0 for number in attempted_step_numbers):

                st.error("Step numbers must be positive integers.")
                st.stop()

            if len(set(attempted_step_numbers)) != len(attempted_step_numbers):

                st.error("Duplicate step numbers are not allowed.")
                st.stop()

        except ValueError:

            st.error("Enter step numbers separated by commas.")
            st.stop()


    # Start a new incident and create unique checkbox keys.

    st.session_state.incident_number += 1

    # Save employee issue details.

    st.session_state.incident_inputs = {
        "employee_id": employee_id,
        "location": location,
        "service": service,
        "operating_system": operating_system,
        "symptom": symptom
    }

    st.session_state.completed_steps = attempted_step_numbers


    # Always begin without resolution confirmation.

    with st.spinner("Analyzing your IT incident..."):

        result = process_incident(
            employee_id=employee_id,
            location=location,
            service=service,
            operating_system=operating_system,
            symptom=symptom,
            attempted_step_numbers=attempted_step_numbers,
            is_resolved=None
        )

    st.session_state.incident_result = result

    # Clear the previous confirmation form's checkbox state.
    # Unique keys also prevent old checkbox selections being reused.


# -----------------------------------------
# DISPLAY THE CURRENT RESULT
# -----------------------------------------

result = st.session_state.incident_result

if result:

    display_incident_result(result)


    # -----------------------------------------
    # STAGE 2: EMPLOYEE CONFIRMATION
    # -----------------------------------------

    if result.get("stage") == "troubleshooting_ready":

        st.divider()

        st.subheader("Stage 2: Confirm Troubleshooting")

        st.info(
            "Follow the troubleshooting instructions above. "
            "Then mark the steps you actually completed and "
            "confirm whether the issue is resolved."
        )

        troubleshooting_steps = result.get(
            "troubleshooting_steps",
            []
        )

        with st.form("confirmation_form"):

            st.write("**Mark completed troubleshooting steps:**")

            selected_completed_steps = []

            for step in troubleshooting_steps:

                step_number = step["step_number"]

                was_completed = (
                    step_number in st.session_state.completed_steps
                )

                completed = st.checkbox(
                    f"Step {step_number} completed",
                    value=was_completed,
                    key=(
                        f"completed_step_"
                        f"{st.session_state.incident_number}_"
                        f"{step_number}"
                    )
                )

                if completed:

                    selected_completed_steps.append(step_number)


            resolution_choice = st.radio(
                "After trying the steps, is the issue resolved?",
                ["Yes", "No"]
            )

            confirmation_submitted = st.form_submit_button(
                "Submit Confirmation",
                use_container_width=True
            )


        # -----------------------------------------
        # PROCESS EMPLOYEE CONFIRMATION
        # -----------------------------------------

        if confirmation_submitted:

            is_resolved = resolution_choice == "Yes"

            inputs = st.session_state.incident_inputs

            with st.spinner("Updating incident result..."):

                final_result = process_incident(
                    employee_id=inputs["employee_id"],
                    location=inputs["location"],
                    service=inputs["service"],
                    operating_system=inputs["operating_system"],
                    symptom=inputs["symptom"],
                    attempted_step_numbers=selected_completed_steps,
                    is_resolved=is_resolved
                )

            st.session_state.completed_steps = selected_completed_steps

            st.session_state.incident_result = final_result

            st.rerun()


# -----------------------------------------
# START A NEW INCIDENT
# -----------------------------------------

if result:

    st.divider()

    if st.button(
        "Start a New Incident",
        use_container_width=True
    ):

        st.session_state.incident_result = None
        st.session_state.incident_inputs = None
        st.session_state.completed_steps = []

        st.rerun()
