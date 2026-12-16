"""Project-derived HOQ draft inputs for the Restaurant Billing System.

Ratings are a reasoned starting point from stakeholder requirements, SRS IDs,
process groups, and module allocation. They are not survey measurements.
"""

MODULES = [
    ("M01", "Order capture"),
    ("M02", "Menu / pricing"),
    ("M03", "Billing / tax"),
    ("M04", "Customer feedback"),
    ("M05", "Inventory"),
    ("M06", "Supplier feedback"),
    ("M07", "Defect / CAPA"),
    ("M08", "Account / access"),
    ("M09", "Quality reports"),
    ("M10", "Reliability / recovery"),
]

# Importance is a provisional 1–5 assessment of stakeholder/process criticality.
# Relationship order matches MODULES; 9=strong, 3=medium, 1=weak, 0=none.
VOICES = [
    {"id": "V01", "voice": "Guest: correct items and quantities on order.", "importance": 5,
     "evidence": "FR-01 / P01 order accuracy. Validate with guest feedback, order corrections, and remake reasons."},
    {"id": "V02", "voice": "Guest: accurate, itemized bill and transparent tax.", "importance": 5,
     "evidence": "FR-02 / P02 billing. Validate with bill audits, billing-accuracy feedback, and correction records."},
    {"id": "V03", "voice": "Guest: easy way to rate experience and report an issue.", "importance": 4,
     "evidence": "FR-03 / P03 feedback. Validate with feedback completion, issue themes, and customer interviews."},
    {"id": "V04", "voice": "Waiter: fast, correct order entry.", "importance": 5,
     "evidence": "FR-04 / P01 order capture. Validate with waiter walkthroughs, entry corrections, and service-time records."},
    {"id": "V05", "voice": "Waiter: clear status and traceable handoff.", "importance": 4,
     "evidence": "FR-05 / P04 service handoff. Validate with handoff observations, order changes, and missed-item records."},
    {"id": "V06", "voice": "Cashier: accurate, reliable bill and safe retry.", "importance": 5,
     "evidence": "FR-06 / P02 billing. Validate with duplicate-bill checks, bill audits, and cashier walkthroughs."},
    {"id": "V07", "voice": "Chef: readable ticket and dependable stock visibility.", "importance": 5,
     "evidence": "FR-07 / P05 kitchen inventory. Validate with stock counts, shortage records, and chef feedback."},
    {"id": "V08", "voice": "Manager: actionable feedback, defect trend and verified follow-up.", "importance": 5,
     "evidence": "FR-08 / P06 CAPA. Validate with issue closure evidence, recurrence, and manager review."},
    {"id": "V09", "voice": "Owner: quality goals and evidence with period and denominator.", "importance": 5,
     "evidence": "FR-09 / P07 management review. Validate with approved CTQs, reporting needs, and source/denominator checks."},
    {"id": "V10", "voice": "Supplier: report process issue and see own follow-up.", "importance": 4,
     "evidence": "FR-10 / P08 supplier feedback. Validate with supplier interviews, response counts, and closure time."},
    {"id": "V11", "voice": "Developer: reproduce defects and verify fixes/releases.", "importance": 5,
     "evidence": "FR-11 / P09 software quality. Validate with defect records, regression evidence, and recurrence."},
    {"id": "V12", "voice": "System Admin: individual accounts and controlled access lifecycle.", "importance": 5,
     "evidence": "FR-12 / P10 account lifecycle. Validate with access reviews, role-change audits, and session-revocation checks."},
]

RELATIONSHIPS = {
    "V01": [9, 3, 1, 0, 1, 0, 1, 1, 1, 3],
    "V02": [3, 3, 9, 0, 0, 0, 1, 1, 3, 3],
    "V03": [1, 0, 1, 9, 0, 0, 3, 1, 3, 3],
    "V04": [9, 3, 0, 0, 0, 0, 1, 3, 1, 3],
    "V05": [9, 0, 3, 0, 1, 0, 1, 3, 1, 9],
    "V06": [3, 3, 9, 0, 0, 0, 1, 3, 3, 9],
    "V07": [3, 1, 0, 0, 9, 3, 1, 1, 3, 3],
    "V08": [1, 1, 1, 9, 3, 3, 9, 1, 9, 3],
    "V09": [1, 1, 3, 3, 3, 3, 3, 1, 9, 3],
    "V10": [0, 0, 0, 0, 3, 9, 3, 3, 3, 1],
    "V11": [3, 3, 3, 3, 3, 1, 9, 3, 3, 9],
    "V12": [1, 1, 1, 1, 1, 1, 1, 9, 3, 3],
}


def calculate_priorities(importance=None, relationships=None):
    """Return weighted module priorities and relative shares for a complete HOQ."""
    importance = importance or {voice["id"]: voice["importance"] for voice in VOICES}
    relationships = relationships or RELATIONSHIPS
    totals = {}
    for index, (module_id, module_name) in enumerate(MODULES):
        totals[module_id] = sum(
            int(importance[voice["id"]]) * int(relationships[voice["id"]][index])
            for voice in VOICES
        )
    grand_total = sum(totals.values())
    shares = {key: (value / grand_total if grand_total else 0) for key, value in totals.items()}
    return totals, shares
