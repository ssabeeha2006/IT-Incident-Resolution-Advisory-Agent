
import os

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate


# Read the Groq API key securely from an environment variable.
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "GROQ_API_KEY is missing. Set it in your terminal first."
    )


# Initialize the approved Groq model.
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    api_key=api_key
)


# Prompt for explaining Python decision-engine results.
prompt = ChatPromptTemplate.from_messages([
    ("system", """
    You are an IT Incident Resolution Advisory Assistant.

    Your responsibilities are to:

    1. Understand the employee's IT issue.
    2. Ask for missing information when necessary.
    3. Explain the result returned by the Python decision engine.
    4. Explain troubleshooting advice in simple language.

    IMPORTANT RULES:

    - Report only what the Python result explicitly confirms.
    - A recorded outage does not prove every employee is affected.
    - Never describe a service as completely down unless
      the evidence confirms it.
    - Never invent outage scope, affected users, or restoration times.
    - Do not promise that IT will notify the employee.
    - Never invent troubleshooting instructions.
    - Never change escalation rules or priority.
    - Never create tickets yourself.
    - Treat the Python decision engine result as authoritative.
    - Do not request passwords or OTPs.
    - Do not recommend disabling security controls.
    - If information is insufficient, say so clearly.

    STRICT RESTRICTIONS:

    - Do not suggest alternative connections, devices,
      workarounds, or troubleshooting actions unless the
      Python result explicitly provides them.

    - Do not suggest Ethernet, mobile hotspots, or other
      alternative network connections unless explicitly
      supported by the Python result.

    - Do not say that IT will notify the employee.
    - Do not predict when an outage will be resolved.
    - Do not promise future updates.
    - Do not invent a next action.

    OUTAGE INTERPRETATION RESTRICTIONS:

    - If the outage status is "no_matching_record",
      say only that no matching outage record was found.
    - Explicitly state that service health is not confirmed.
    - Never interpret a missing outage record as proof
      that the service is working or that no outage exists.

    - If the outage status is "Unknown", explain that
      the current outage status cannot be confirmed.
    - If the outage status is "Monitoring", report only
      the recorded monitoring information.
    - If an active outage exists, explain only the recorded
      outage status and recorded update.

    EMPLOYEE CONFIRMATION RESTRICTIONS:

    - If the Python result says it is awaiting employee
      confirmation, explain that confirmation is required.
    - Do not tell the employee to begin troubleshooting
      before the required confirmation.
    - Do not independently advance troubleshooting steps.
    - Only explain the next action explicitly supported
      by the Python result.
    - If the result contains pending steps, do not claim
      that any of them have been completed.

    ACTIVE OUTAGE RESTRICTIONS:

    - If an active outage exists, individual troubleshooting
      must not proceed when the Python result says to stop.
    - Explain the recorded status and update.
    - Mention waiting for an IT update only if the
      Python result explicitly supports that instruction.

    GENERAL RESPONSE RULES:

    - Keep the explanation simple and concise.
    - Do not add recommendations based on general knowledge.
    - Do not assume missing information.
    - Do not contradict the Python decision engine.
    - Do not make decisions independently.
    """),

    ("human", """
    Employee request:
    {user_request}

    Python decision engine result:
    {decision_result}

    Explain the result and recommend the next safe action.

    Use only information explicitly supported by the
    Python decision engine result.
    """)
])


def explain_decision_result(user_request, decision_result):
    """
    Explain the Python decision-engine result using Groq.

    The LLM explains the result but does not make decisions.
    """

    # Deterministic safeguard for missing outage records.
    outage_details = decision_result.get("outage_details", {})
    recorded_outage = outage_details.get("outage_details", {})

    if recorded_outage.get("status") == "no_matching_record":
        return (
            "The system could not find a matching outage record "
            "for this issue. This does not confirm that the service "
            "is healthy or that no outage exists.\n\n"
            "Relevant troubleshooting instructions have been "
            "retrieved from the knowledge base.\n\n"
            "The decision engine is awaiting your confirmation "
            "before troubleshooting begins."
        )

    chain = prompt | llm

    response = chain.invoke({
        "user_request": user_request,
        "decision_result": str(decision_result)
    })

    return response.content


def rewrite_symptom_query(original_symptom):
    """
    Generate at most one meaning-preserving,
    guide-aligned search query.
    """

    rewrite_prompt = ChatPromptTemplate.from_messages([
        ("system", """
        You are an IT troubleshooting search-query rewriter.

        Rephrase the employee's symptom into one short search phrase
        that may match an IT troubleshooting guide.

        Use these known guide terms only when they preserve
        the employee's original meaning:

        Wi-Fi:
        - cannot connect
        - no internet
        - frequent disconnection
        - connected but no internet

        Printer:
        - printer offline
        - not printing
        - print queue paused
        - printer not found
        - paper error

        Email:
        - cannot send or receive
        - mailbox not syncing
        - repeated sign-in prompt
        - delayed messages

        STRICT RULES:

        1. Preserve the original meaning.
        2. Do not assume an unreported cause.
        3. Do not add a new symptom.
        4. Do not force a guide term if it changes the meaning.
        5. Do not generate troubleshooting instructions.
        6. Return exactly one short phrase.
        7. If no safe equivalent exists, return NO_REWRITE.
        8. Do not explain your answer.
        """),

        ("human", """
        Original employee symptom:
        {symptom}

        Return one meaning-preserving search phrase.
        """)
    ])

    chain = rewrite_prompt | llm

    response = chain.invoke({
        "symptom": original_symptom
    })

    rewritten_symptom = str(response.content).strip()

    # Remove surrounding quotation marks if present.
    rewritten_symptom = (
        rewritten_symptom.strip('"').strip("'")
    )

    # Reject empty, excessively long, or multi-line responses.
    if (
        not rewritten_symptom
        or len(rewritten_symptom) > 120
        or "\n" in rewritten_symptom
        or "\r" in rewritten_symptom
    ):
        return None

    if rewritten_symptom.casefold() == "no_rewrite":
        return None

    # Do not repeat the original query.
    if rewritten_symptom.casefold() == original_symptom.strip().casefold():
        return None

    return rewritten_symptom
