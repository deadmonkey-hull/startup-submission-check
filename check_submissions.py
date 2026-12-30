"""Validate and structure startup submissions before a person reviews them.

Usage: python check_submissions.py submissions.json > checked.json
"""

import json
import re
import sys
from urllib.parse import urlparse

# Assumed form fields and stages. Replace with the ones on the real form.
REQUIRED = ["startup_name", "website", "contact_email", "canton", "development_stage", "description"]
STAGES = ["idea", "prototype", "early revenue", "growth"]
LEGAL_FORMS = r"\b(ag|sa|gmbh|sarl|sàrl|ltd)\b"


def domain(website):
    """https://www.Foo.example/en -> foo.example, or "" if there is no real domain"""
    if "://" not in website:
        website = "https://" + website
    try:
        host = (urlparse(website).hostname or "").removeprefix("www.")
    except ValueError:  # e.g. an unclosed "["
        return ""
    return host if re.fullmatch(r"[\w-]+(\.[\w-]+)+", host) else ""


def name_key(name):
    """GlacierSense AG and Glacier Sense -> glaciersense"""
    return re.sub(r"[\W_]+", "", re.sub(LEGAL_FORMS, "", name.lower()))


def clean(raw):
    """Keep only the known fields, in one format.

    Everything else is dropped. Badge and payment data should not be sent
    here at all, but if it is, the reviewer still never sees it.
    """
    data = {field: str(raw.get(field) or "").strip() for field in REQUIRED}
    # An invalid website stays as typed, so the reviewer can see what was entered.
    data["website"] = domain(data["website"]) or data["website"]
    data["contact_email"] = data["contact_email"].lower()
    data["canton"] = data["canton"].upper()
    data["development_stage"] = data["development_stage"].lower()
    return data


def find_problems(data):
    problems = [{"field": f, "problem": "missing"} for f in REQUIRED if not data[f]]
    if data["website"] and not domain(data["website"]):
        problems.append({"field": "website", "problem": "not a valid website"})
    if data["contact_email"] and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data["contact_email"]):
        problems.append({"field": "contact_email", "problem": "not a valid address"})
    if data["development_stage"] and data["development_stage"] not in STAGES:
        problems.append({"field": "development_stage", "problem": "unknown stage"})
    return problems


def check(submissions):
    results = []
    first_seen = {}  # ("domain" or "name", value) -> id of the first submission with it

    for raw in sorted(submissions, key=lambda s: s["received_at"]):
        data = clean(raw)
        problems = find_problems(data)

        keys = [("domain", domain(data["website"])), ("name", name_key(data["startup_name"]))]
        matches = [(kind, first_seen[kind, value]) for kind, value in keys if value and (kind, value) in first_seen]

        if matches:
            status = "possible_duplicate"
        elif problems:
            status = "needs_information"
        else:
            status = "ready_for_review"

        results.append({
            "id": raw["id"],
            "received_at": raw["received_at"],
            "status": status,
            "problems": problems,
            "duplicate_of": matches[0][1] if matches else None,
            "matched_on": [kind for kind, _ in matches],
            "data": data,
        })
        for kind, value in keys:
            if value:
                first_seen.setdefault((kind, value), raw["id"])

    return results


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as file:
        print(json.dumps(check(json.load(file)), indent=2, ensure_ascii=False))
