# What does this function do?
# 1. Reads escalation_rules.json.
# 2. Finds the rule for the reported service.
# 3. Checks whether the symptom matches a configured keyword.
# 4. Compares completed attempts with the escalation threshold.
# 5. Returns whether human IT review is required.



import json
import os
import re


def check_escalation(service, symptom, completed_attempts):
    """
    Check whether an issue matches an escalation rule
    and whether the attempt threshold has been reached.
    """

    file_path = os.path.join(
        os.path.dirname(__file__),
        "data",
        "escalation_rules.json"
    )

    if not isinstance(completed_attempts, int) or isinstance(completed_attempts, bool) or completed_attempts < 0:
        return {
            "success": False,
            "message": "Completed attempts must be a non-negative integer.",
            "escalation_required": False
        }

    if not all(
        isinstance(value, str) and value.strip()
        for value in [service, symptom]
    ):
        return {
            "success": False,
            "message": "Service and symptom are required.",
            "escalation_required": False
        }

    if not os.path.exists(file_path):
        return {
            "success": False,
            "message": "Escalation rules file is unavailable.",
            "escalation_required": False
        }

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        rules = data.get("rules", [])

        for rule in rules:

            if rule["service"].casefold() != service.strip().casefold():
                continue

            symptom_words = set(
                re.findall(r"[a-z0-9]+", symptom.casefold())
            )

            matched_keywords = []

            for keyword in rule["symptom_keywords"]:
                keyword_words = set(
                    re.findall(r"[a-z0-9]+", keyword.casefold())
                )

                if keyword_words and keyword_words.issubset(symptom_words):
                    matched_keywords.append(keyword)

            if not matched_keywords:
                continue

            threshold = rule["escalate_after_attempts"]
            escalation_required = completed_attempts >= threshold

            return {
                "success": True,
                "message": (
                    "Escalation threshold reached."
                    if escalation_required
                    else "Escalation threshold not yet reached."
                ),
                "service": service,
                "matched_keywords": matched_keywords,
                "completed_attempts": completed_attempts,
                "escalate_after_attempts": threshold,
                "default_priority": rule["default_priority"],
                "rule_status": rule["rule_status"],
                "escalation_required": escalation_required
            }

        return {
            "success": True,
            "message": "No matching escalation rule was found.",
            "escalation_required": False
        }

    except (OSError, json.JSONDecodeError, KeyError, TypeError) as error:
        return {
            "success": False,
            "message": f"Unable to evaluate escalation rules: {error}",
            "escalation_required": False
        }


if __name__ == "__main__":

    result = check_escalation(
        "Printer",
        "printer offline",
        2
    )

    print("\n========== ESCALATION RESULT ==========")
    print(result)
