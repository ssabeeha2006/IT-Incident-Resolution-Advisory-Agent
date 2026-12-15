
import csv
import os
import re
from pypdf import PdfReader
from datetime import datetime

# Create check_network_status()
# File: lookup_tools.py

# This function will:
# 1. Read data/outages.csv.
# 2. Match the employee's location and service.
# 3. Return matching outage information.
# 4. Distinguish active, monitoring, resolved and unknown statuses.
# 5. Report when no matching record exists.
# 6. Never assume that no matching record means the service is healthy.


def check_network_status(location, service):
    """
    Check outage records for a given location and service.
    """

    file_path = os.path.join(
        os.path.dirname(__file__),
        "data",
        "outages.csv"
    )

    if not os.path.exists(file_path):
        return {
            "success": False,
            "status": "unknown",
            "message": "Outage data file is unavailable.",
            "records": []
        }

    matching_records = []

    try:
        with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            required_columns = {
                "outage_ref",
                "location",
                "service",
                "status",
                "update_text",
                "last_updated"
            }

            if not required_columns.issubset(set(reader.fieldnames or [])):
                return {
                    "success": False,
                    "status": "unknown",
                    "message": "Outage data has an invalid structure.",
                    "records": []
                }

            for row in reader:
                if (
                    row["location"].strip().casefold() == location.strip().casefold()
                    and row["service"].strip().casefold() == service.strip().casefold()
                ):
                    matching_records.append(row)

        if not matching_records:
            return {
                "success": True,
                "status": "no_matching_record",
                "message": "No matching outage record was found. Service health is not confirmed.",
                "records": []
            }

        active_records = [
            row for row in matching_records
            if row["status"].strip().casefold() == "active"
        ]

        monitoring_records = [
            row for row in matching_records
            if row["status"].strip().casefold() == "monitoring"
        ]

        unknown_records = [
            row for row in matching_records
            if row["status"].strip().casefold()
            not in {"active", "monitoring", "resolved"}
        ]

        if active_records:
            result_status = "active"
            message = "An active outage was found. Individual troubleshooting should not proceed."

        elif monitoring_records:
            result_status = "monitoring"
            message = "A matching outage is under monitoring. Check with IT support before proceeding."

        elif unknown_records:
            result_status = "unknown"
            message = "The outage status is unknown or unrecognised. Human verification is required."

        else:
            result_status = "resolved"
            message = "Matching outage records are marked resolved. This does not independently confirm current service health."

        return {
            "success": True,
            "status": result_status,
            "message": message,
            "records": matching_records
        }

    except (OSError, csv.Error) as error:
        return {
            "success": False,
            "status": "unknown",
            "message": f"Unable to read outage data: {error}",
            "records": []
        }


# Our function search_incident_history() will:
# 1. Read data/incidents.csv.
# 2. Match the employee's location.
# 3. Match the affected service.
# 4. Match the operating system.
# 5. Compare the reported symptom with historical symptoms.
# 6. Return relevant incidents, resolution summaries, statuses and source references.


def search_incident_history(location, service, operating_system, symptom):
    """
    Search historical incidents using location, service,
    operating system, and symptom similarity.
    """

    file_path = os.path.join(
        os.path.dirname(__file__),
        "data",
        "incidents.csv"
    )

    if not all([
        isinstance(value, str) and value.strip()
        for value in [location, service, operating_system, symptom]
    ]):
        return {
            "success": False,
            "message": "All search details are required.",
            "records": []
        }

    if not os.path.exists(file_path):
        return {
            "success": False,
            "message": "Incident history file is unavailable.",
            "records": []
        }

    required_columns = {
        "incident_ref",
        "location",
        "service",
        "operating_system",
        "symptom",
        "resolution_summary",
        "status",
        "related_outage_ref",
        "last_updated"
    }

    stop_words = {"the", "a", "an", "is", "to", "my", "and", "of", "on"}

    def get_keywords(text):
        words = set(re.findall(r"[a-z0-9]+", text.casefold()))
        return words - stop_words

    try:
        with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            if not required_columns.issubset(set(reader.fieldnames or [])):
                return {
                    "success": False,
                    "message": "Incident history file has an invalid structure.",
                    "records": []
                }

            query_words = get_keywords(symptom)

            if not query_words:
                return {
                    "success": False,
                    "message": "The symptom does not contain searchable keywords.",
                    "records": []
                }

            matching_records = []

            for row in reader:

                if (
                    row["location"].strip().casefold() != location.strip().casefold()
                    or row["service"].strip().casefold() != service.strip().casefold()
                    or row["operating_system"].strip().casefold()
                    != operating_system.strip().casefold()
                ):
                    continue

                incident_words = get_keywords(row["symptom"])
                common_words = query_words.intersection(incident_words)

                if not common_words:
                    continue

                relevance_score = round(
                    len(common_words) / len(query_words), 2
                )

                matching_records.append({
                    **row,
                    "relevance_score": relevance_score,
                    "source_file": "data/incidents.csv",
                    "source_ref": row["incident_ref"]
                })

        matching_records.sort(
            key=lambda record: (
                record["relevance_score"],
                record["last_updated"]
            ),
            reverse=True
        )

        if not matching_records:
            return {
                "success": True,
                "message": "No relevant historical incidents were found.",
                "records": []
            }

        return {
            "success": True,
            "message": f"Found {len(matching_records)} relevant historical incident(s).",
            "records": matching_records
        }

    except (OSError, csv.Error) as error:
        return {
            "success": False,
            "message": f"Unable to read incident history: {error}",
            "records": []
        }


# Implement retrieve_troubleshooting_steps()
# What this function does:
# - Reads your actual PDF guide.
# - Identifies the requested service.
# - Selects Windows or macOS instructions.
# - Checks whether the reported symptom is covered.
# - Returns the numbered steps and source reference.
# - Returns a clear message if no suitable guidance is found.
    
def retrieve_troubleshooting_steps(service, operating_system, symptom):
    """
    Retrieve troubleshooting steps from the approved project PDF source.
    The current PDF is synthetic demonstration material, not approved policy.
    """

    file_path = os.path.join(
        os.path.dirname(__file__),
        "knowledge_base",
        "IT_Troubleshooting_Guide.pdf"
    )

    if not all(
        isinstance(value, str) and value.strip()
        for value in [service, operating_system, symptom]
    ):
        return {
            "success": False,
            "message": "Service, operating system and symptom are required.",
            "steps": [],
            "source": None
        }

    supported_services = {
        "wi-fi": "Wi-Fi connectivity",
        "printer": "Printer problems",
        "email": "Email problems"
    }

    supported_os = {"windows", "macos"}

    service_key = service.strip().casefold()
    os_key = operating_system.strip().casefold()

    if service_key not in supported_services:
        return {
            "success": False,
            "message": "Unsupported service.",
            "steps": [],
            "source": None
        }

    if os_key not in supported_os:
        return {
            "success": False,
            "message": "Unsupported operating system.",
            "steps": [],
            "source": None
        }

    if not os.path.exists(file_path):
        return {
            "success": False,
            "message": "Troubleshooting PDF is unavailable.",
            "steps": [],
            "source": None
        }

    try:
        reader = PdfReader(file_path)

        if reader.is_encrypted:
            return {
                "success": False,
                "message": "The troubleshooting PDF is encrypted.",
                "steps": [],
                "source": None
            }

        page_texts = [page.extract_text() or "" for page in reader.pages]
        full_text = "\n".join(page_texts)

        if not full_text.strip():
            return {
                "success": False,
                "message": "No readable text was found in the PDF.",
                "steps": [],
                "source": None
            }

        # Find the requested service section.
        service_heading = supported_services[service_key]

        service_pattern = re.compile(
            rf"(?im)^\s*(?:\d+\.\s*)?{re.escape(service_heading)}\s*$"
        )

        service_match = service_pattern.search(full_text)

        if not service_match:
            return {
                "success": True,
                "message": "The requested service section was not found.",
                "steps": [],
                "source": None
            }

        # Stop at the next numbered service heading.
        next_service = re.search(
            r"(?im)^\s*[23]\.\s+(?:Wi-Fi connectivity|Printer problems|Email problems)\s*$",
            full_text[service_match.end():]
        )

        if next_service:
            service_text = full_text[
                service_match.end():
                service_match.end() + next_service.start()
            ]
        else:
            service_text = full_text[service_match.end():]

        # Check whether the symptom is covered by the guide.
        symptom_match = re.search(
            r"(?im)^\s*Symptoms?\s*:\s*(.+?)(?=\n\s*(?:Windows|macOS)\b)",
            service_text,
            re.DOTALL
        )

        if not symptom_match:
            return {
                "success": True,
                "message": "The guide does not contain a readable symptom description for this service.",
                "steps": [],
                "source": None
            }

        symptom_description = symptom_match.group(1)

        def keywords(value):
            words = set(re.findall(r"[a-z0-9]+", value.casefold()))
            ignored = {
                "the", "a", "an", "is", "to", "and",
                "or", "of", "on", "my", "with", "but"
            }
            return words - ignored

        query_words = keywords(symptom)
        guide_words = keywords(symptom_description)

        common_words = query_words.intersection(guide_words)

        if not query_words or not common_words:
            return {
                "success": True,
                "message": "The reported symptom does not clearly match the guide. Human IT review is required.",
                "steps": [],
                "source": None
            }

        relevance_score = round(
            len(common_words) / len(query_words), 2
        )

        # Find the requested operating-system section.
        os_heading = "Windows" if os_key == "windows" else "macOS"

        os_pattern = re.compile(
            rf"(?im)^\s*{re.escape(os_heading)}\s*$"
        )

        os_match = os_pattern.search(service_text)

        if not os_match:
            return {
                "success": True,
                "message": "Instructions for this operating system were not found.",
                "steps": [],
                "source": None
            }

        remaining_text = service_text[os_match.end():]

        # Stop at the next operating-system heading or safety section.
        next_heading = re.search(
            r"(?im)^\s*(?:Windows|macOS|Do not:)\s*$",
            remaining_text
        )

        if next_heading:
            os_text = remaining_text[:next_heading.start()]
        else:
            os_text = remaining_text

        # Extract numbered steps.
        step_matches = re.findall(
            r"(?m)^\s*(\d+)\s+(.+?)(?=^\s*\d+\s+|^\s*Do not:|\Z)",
            os_text,
            re.DOTALL
        )

        steps = []

        for number, description in step_matches:
            description = " ".join(description.split())

            if description:
                steps.append({
                    "step_number": int(number),
                    "instruction": description
                })

        if not steps:
            return {
                "success": True,
                "message": "No numbered troubleshooting steps could be extracted. Human review is required.",
                "steps": [],
                "source": None
            }

        source_pages = [
            index + 1
            for index, page_text in enumerate(page_texts)
            if service_heading.casefold() in page_text.casefold()
        ]

        return {
            "success": True,
            "message": "Relevant troubleshooting instructions retrieved from the PDF.",
            "service": service,
            "operating_system": operating_system,
            "matched_symptom": symptom,
            "relevance_score": relevance_score,
            "steps": steps,
            "source": {
                "file": "knowledge_base/IT_Troubleshooting_Guide.pdf",
                "pages": source_pages,
                "document_status": "Synthetic demonstration document - not approved policy"
            }
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Unable to retrieve troubleshooting instructions: {error}",
            "steps": [],
            "source": None
        }


# Implement create_ticket()
# We'll use a conservative approach:
# 1. Validate the employee ID, location, issue and priority.
# 2. Read the existing tickets.csv.
# 3. Check for an existing ticket with the same employee, location and issue.
# 4. If a possible duplicate exists, return its ticket ID without creating another.
# 5. Otherwise, generate a unique ticket ID and append the new ticket.

def create_ticket(employee_id, location, issue, priority):
    """
    Create a support ticket after checking for possible duplicates.
    Existing matching tickets are treated as possible duplicates
    because the current CSV does not contain a status column.
    """

    file_path = os.path.join(
        os.path.dirname(__file__),
        "data",
        "tickets.csv"
    )

    # Validate required information
    values = [employee_id, location, issue, priority]

    if not all(
        isinstance(value, str) and value.strip()
        for value in values
    ):
        return {
            "success": False,
            "message": "All ticket details are required.",
            "ticket_id": None
        }

    employee_id = employee_id.strip()
    location = location.strip()
    issue = issue.strip()
    priority = priority.strip().capitalize()

    if priority not in {"Low", "Medium", "High"}:
        return {
            "success": False,
            "message": "Invalid priority. Use Low, Medium, or High.",
            "ticket_id": None
        }

    if not os.path.exists(file_path):
        return {
            "success": False,
            "message": "Ticket data file is unavailable.",
            "ticket_id": None
        }

    required_columns = {
        "ticket_id",
        "employee_id",
        "location",
        "issue",
        "priority",
        "created_at"
    }

    try:
        with open(
            file_path,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            if not required_columns.issubset(
                set(reader.fieldnames or [])
            ):
                return {
                    "success": False,
                    "message": "Ticket CSV has an invalid structure.",
                    "ticket_id": None
                }

            existing_tickets = list(reader)

        # Check for a possible duplicate
        for ticket in existing_tickets:

            same_employee = (
                ticket["employee_id"].strip().casefold()
                == employee_id.casefold()
            )

            same_location = (
                ticket["location"].strip().casefold()
                == location.casefold()
            )

            same_issue = (
                ticket["issue"].strip().casefold()
                == issue.casefold()
            )

            if same_employee and same_location and same_issue:
                return {
                    "success": True,
                    "created": False,
                    "message": (
                        "A possible duplicate ticket already exists. "
                        "Human review is required."
                    ),
                    "ticket_id": ticket["ticket_id"],
                    "duplicate": True
                }

        # Generate a new ticket ID
        existing_numbers = []

        for ticket in existing_tickets:
            ticket_id = ticket["ticket_id"].strip()

            match = re.fullmatch(r"T-(\d+)", ticket_id)

            if match:
                existing_numbers.append(int(match.group(1)))

        next_number = max(existing_numbers, default=3000) + 1
        new_ticket_id = f"T-{next_number}"

        # Prepare new ticket
        new_ticket = {
            "ticket_id": new_ticket_id,
            "employee_id": employee_id,
            "location": location,
            "issue": issue,
            "priority": priority,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        # Append without replacing existing records
        with open(
            file_path,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "ticket_id",
                    "employee_id",
                    "location",
                    "issue",
                    "priority",
                    "created_at"
                ]
            )

            writer.writerow(new_ticket)

        return {
            "success": True,
            "created": True,
            "message": "Support ticket created successfully.",
            "ticket_id": new_ticket_id,
            "duplicate": False,
            "ticket": new_ticket
        }

    except (OSError, csv.Error) as error:
        return {
            "success": False,
            "message": f"Unable to create ticket: {error}",
            "ticket_id": None
        }



if __name__ == "__main__":

    result = create_ticket(
        "EMP-1042",
        "Pune",
        "Printer offline - Windows",
        "Medium"
    )

    print("\n========== TICKET RESULT ==========")
    print(result)