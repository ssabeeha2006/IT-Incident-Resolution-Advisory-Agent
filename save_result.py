
import json
import os
import hashlib
import uuid
from datetime import datetime


def save_advisory_result(
    user_inputs,
    outcome,
    evidence=None,
    missing_information=None,
    limitations=None,
    human_review_required=False
):
    """
    Save one completed advisory result locally.

    Existing results are preserved.
    Duplicate results are not saved again.
    """

    data_folder = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "data"
    )

    os.makedirs(data_folder, exist_ok=True)

    file_path = os.path.join(
        data_folder,
        "advisory_results.json"
    )

    record = {
        "result_id": str(uuid.uuid4()),
        "saved_at": datetime.now().astimezone().isoformat(),
        "user_inputs": user_inputs or {},
        "outcome": outcome,
        "evidence": evidence or [],
        "missing_information": missing_information or [],
        "limitations": limitations or [],
        "human_review_required": bool(human_review_required)
    }

    try:
        # Read previously saved results.
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as file:
                saved_results = json.load(file)

            if not isinstance(saved_results, list):
                return {
                    "success": False,
                    "message": "Saved results file has an invalid format."
                }
        else:
            saved_results = []

        # Create a fingerprint without the ID and save time.
        fingerprint_data = {
            key: value
            for key, value in record.items()
            if key not in ("result_id", "saved_at")
        }

        fingerprint_text = json.dumps(
            fingerprint_data,
            sort_keys=True,
            default=str
        )

        fingerprint = hashlib.sha256(
            fingerprint_text.encode("utf-8")
        ).hexdigest()

        # Check whether the same result already exists.
        for old_record in saved_results:
            old_data = {
                key: value
                for key, value in old_record.items()
                if key not in ("result_id", "saved_at")
            }

            old_text = json.dumps(
                old_data,
                sort_keys=True,
                default=str
            )

            old_fingerprint = hashlib.sha256(
                old_text.encode("utf-8")
            ).hexdigest()

            if fingerprint == old_fingerprint:
                return {
                    "success": True,
                    "duplicate": True,
                    "message": "This advisory result is already saved.",
                    "result_id": old_record.get("result_id")
                }

        # Add the new result without overwriting old records.
        saved_results.append(record)

        temporary_path = file_path + ".tmp"

        with open(temporary_path, "w", encoding="utf-8") as file:
            json.dump(
                saved_results,
                file,
                indent=4,
                ensure_ascii=False,
                default=str
            )

        os.replace(temporary_path, file_path)

        return {
            "success": True,
            "duplicate": False,
            "message": "Advisory result saved successfully.",
            "result_id": record["result_id"],
            "file_path": file_path
        }

    except (OSError, json.JSONDecodeError, TypeError, ValueError) as error:
        return {
            "success": False,
            "message": f"Could not save advisory result: {error}"
        }





from save_result import save_advisory_result

result = save_advisory_result(
    user_inputs={
        "location": "Pune",
        "service": "Printer",
        "issue": "printer offline"
    },
    outcome="Human IT support is required.",
    evidence=[
        "INC-2005",
        "IT_Troubleshooting_Guide.pdf"
    ],
    missing_information=[],
    limitations=[
        "Uses demonstration data."
    ],
    human_review_required=True
)

print(result)
