
from pprint import pprint

from evidence_retriever import retrieve_evidence


result = retrieve_evidence(
    service="Printer",
    operating_system="Windows",
    symptom="printer offline"
)

print("\n========== EVIDENCE RETRIEVAL RESULT ==========")
pprint(result)
