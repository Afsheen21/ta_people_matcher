import argparse
import csv
import json
import os
from collections import Counter

from .matcher import run_matching


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fieldnames):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def main():
    parser = argparse.ArgumentParser(prog="ta_people_matcher")
    parser.add_argument("--applicants", required=True)
    parser.add_argument("--employees", required=True)
    parser.add_argument("--out", default="output")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)

    applicants = read_csv(args.applicants)
    employees = read_csv(args.employees)
    results = run_matching(applicants, employees)

    matches, unmatched, conflicts = [], [], []
    for r in results:
        if r.status == "matched":
            matches.append({
                "applicant_id": r.applicant_id, "employee_id": r.employee_id,
                "confidence": r.confidence, "reason": r.reason,
            })
        elif r.status == "unmatched":
            unmatched.append({"applicant_id": r.applicant_id, "reason": r.reason})
        else:
            conflicts.append({
                "applicant_id": r.applicant_id,
                "candidate_employee_ids": ";".join(r.conflict_employee_ids),
                "reason": r.reason,
            })

    write_csv(os.path.join(args.out, "matches.csv"), matches,
               ["applicant_id", "employee_id", "confidence", "reason"])
    write_csv(os.path.join(args.out, "unmatched_applicants.csv"), unmatched,
               ["applicant_id", "reason"])
    write_csv(os.path.join(args.out, "conflicts.csv"), conflicts,
               ["applicant_id", "candidate_employee_ids", "reason"])

    conf_breakdown = Counter(m["confidence"] for m in matches)
    summary = {
        "total_applicants": len(applicants),
        "total_employees": len(employees),
        "matched": len(matches),
        "unmatched": len(unmatched),
        "conflicts": len(conflicts),
        "confidence_breakdown": {
            "high": conf_breakdown.get("high", 0),
            "medium": conf_breakdown.get("medium", 0),
            "low": conf_breakdown.get("low", 0),
        },
    }
    with open(os.path.join(args.out, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()