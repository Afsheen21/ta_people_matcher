from dataclasses import dataclass, field
from difflib import SequenceMatcher
from typing import Dict, List, Optional

from .normalize import normalize_cnic, normalize_email, normalize_phone, normalize_name

NAME_MATCH_THRESHOLD = 0.86


@dataclass
class MatchResult:
    applicant_id: str
    employee_id: Optional[str]
    confidence: Optional[str]
    reason: str
    status: str
    conflict_employee_ids: List[str] = field(default_factory=list)


def _index_employees(employees):
    idx = {"cnic": {}, "email": {}, "phone": {}}
    for e in employees:
        cnic = normalize_cnic(e.get("cnic", ""))
        email = normalize_email(e.get("personal_email", ""))
        phone = normalize_phone(e.get("cell_number", ""))
        if cnic:
            idx["cnic"].setdefault(cnic, []).append(e["employee_id"])
        if email:
            idx["email"].setdefault(email, []).append(e["employee_id"])
        if phone:
            idx["phone"].setdefault(phone, []).append(e["employee_id"])
    return idx


def match_applicant(applicant, employees, idx):
    aid = applicant["applicant_id"]

    a_cnic = normalize_cnic(applicant.get("cnic", ""))
    a_email = normalize_email(applicant.get("email", ""))
    a_phone = normalize_phone(applicant.get("phone", ""))
    a_name = normalize_name(applicant.get("full_name", ""))

    if a_cnic and a_cnic in idx["cnic"]:
        return _resolve(aid, idx["cnic"][a_cnic], "high", "exact CNIC match")

    if a_email and a_email in idx["email"]:
        return _resolve(aid, idx["email"][a_email], "high", "exact email match")

    if a_phone and a_phone in idx["phone"]:
        return _resolve(aid, idx["phone"][a_phone], "medium", "exact phone match")

    if a_name:
        best_score = 0.0
        best_ids = []
        for e in employees:
            e_name = normalize_name(e.get("employee_name", ""))
            if not e_name:
                continue
            score = SequenceMatcher(None, a_name, e_name).ratio()
            if score > best_score:
                best_score = score
                best_ids = [e["employee_id"]]
            elif score == best_score and score >= NAME_MATCH_THRESHOLD:
                best_ids.append(e["employee_id"])
        if best_score >= NAME_MATCH_THRESHOLD:
            reason = f"fuzzy name match ({best_score:.0%} similarity) -- needs human review"
            return _resolve(aid, best_ids, "low", reason)

    return MatchResult(aid, None, None, "no matching identifier found", "unmatched")


def _resolve(aid, candidate_ids, confidence, reason):
    unique_ids = sorted(set(candidate_ids))
    if len(unique_ids) == 1:
        return MatchResult(aid, unique_ids[0], confidence, reason, "matched")
    return MatchResult(
        aid, None, None,
        f"{reason}, but {len(unique_ids)} different employee records share this value",
        "conflict", conflict_employee_ids=unique_ids,
    )


def run_matching(applicants, employees):
    idx = _index_employees(employees)
    return [match_applicant(a, employees, idx) for a in applicants]