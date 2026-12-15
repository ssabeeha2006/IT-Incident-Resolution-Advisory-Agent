
from lookup_tools import retrieve_troubleshooting_steps
from llm_agent import rewrite_symptom_query


def classify_evidence(result):
    """
    Classify retrieved evidence using keyword coverage.
    """

    if not result.get("success"):
        return {
            "classification": None,
            "reason": "Evidence retrieval failed. Relevance could not be assessed.",
            "steps": [],
            "source": None
        }

    score = result.get("relevance_score", 0)

    if not result.get("steps"):
        return {
            "classification": "Not relevant",
            "reason": result.get(
                "message",
                "No matching troubleshooting evidence was found."
            ),
            "steps": [],
            "source": None
        }

    if score >= 1.0:
        classification = "Relevant"
        reason = "All searchable symptom keywords matched the guide."
        steps = result["steps"]

    elif score > 0:
        classification = "Partly relevant"
        reason = (
            "Only some searchable symptom keywords matched. "
            "This evidence cannot independently support a recommendation."
        )
        steps = []

    else:
        classification = "Not relevant"
        reason = "No sufficient symptom keyword match was found."
        steps = []

    source = result.get("source")

    if source:
        source = dict(source)

        source["section"] = {
            "wi-fi": "1. Wi-Fi connectivity",
            "printer": "2. Printer problems",
            "email": "3. Email problems"
        }.get(
            result.get("service", "").strip().casefold(),
            "Unknown section"
        )

        source.pop("pages", None)
        source["reference_type"] = "Section heading"
        source["page_numbers"] = "Not verified"

    return {
        "classification": classification,
        "reason": reason,
        "steps": steps,
        "source": source
    }


def retrieve_evidence(service, operating_system, symptom):
    """
    Retrieve evidence using the original query.

    If evidence is not Relevant:
    - Request at most one LLM rewrite.
    - Perform at most one additional retrieval.
    - Never use partially relevant instructions.
    - Stop if evidence is still insufficient.
    """

    # STEP 1: Original retrieval
    original_result = retrieve_troubleshooting_steps(
        service,
        operating_system,
        symptom
    )

    original_evidence = classify_evidence(original_result)

    output = {
        "success": original_result.get("success", False),
        "original_query": symptom,
        "final_query": symptom,
        "rewrite_used": False,
        "original_classification": original_evidence["classification"],
        "classification": original_evidence["classification"],
        "reason": original_evidence["reason"],
        "steps": original_evidence["steps"],
        "source": original_evidence["source"],
        "message": original_result.get("message")
    }

    # Stop when original evidence is Relevant.
    if output["classification"] == "Relevant":
        return output

    # Stop if retrieval failed.
    if not original_result.get("success"):
        return output

    # STEP 2: Request one rewrite.
    try:
        rewritten_symptom = rewrite_symptom_query(symptom)

    except Exception as error:
        output["rewrite_error"] = str(error)
        return output

    # Stop if no safe rewrite is available.
    if not rewritten_symptom:
        return output

    rewritten_symptom = rewritten_symptom.strip()

    if rewritten_symptom.casefold() == symptom.strip().casefold():
        return output

    # STEP 3: One additional retrieval only.
    rewritten_result = retrieve_troubleshooting_steps(
        service,
        operating_system,
        rewritten_symptom
    )

    rewritten_evidence = classify_evidence(rewritten_result)

    output.update({
        "success": rewritten_result.get("success", False),
        "final_query": rewritten_symptom,
        "rewrite_used": True,
        "classification": rewritten_evidence["classification"],
        "reason": rewritten_evidence["reason"],
        "steps": rewritten_evidence["steps"],
        "source": rewritten_evidence["source"],
        "message": rewritten_result.get("message")
    })

    return output
