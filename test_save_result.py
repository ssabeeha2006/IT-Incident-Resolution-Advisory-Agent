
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
