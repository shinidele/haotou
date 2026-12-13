import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

DATA = Path("data")
INPUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("review-results.csv")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
by_id = {c["id"]: c for c in companies}

counts = {"verified": 0, "official_home": 0, "broken": 0, "skipped": 0, "pending": 0}
with INPUT.open("r", encoding="utf-8-sig", newline="") as handle:
    for row in csv.DictReader(handle):
        company = by_id.get((row.get("id") or "").strip())
        if not company:
            continue
        result = (row.get("result") or "pending").strip()
        counts[result] = counts.get(result, 0) + 1
        note = (row.get("note") or "").strip()
        url = (row.get("url") or "").strip()
        if not url:
            match = re.search(r"https?://[^\s，。；;]+", note)
            if match:
                url = match.group(0)
        if note:
            company["reviewNote"] = note
        if result == "verified":
            company["status"] = "verified"
            company["lastVerifiedAt"] = date.today().isoformat()
            if url:
                company["careersUrl"] = url
            company["linkType"] = company.get("linkType") or "careers"
        elif result == "official_home":
            company["status"] = "linked"
            if url:
                company["careersUrl"] = url
            company["linkType"] = "official_home"
        elif result == "broken":
            company["status"] = "review"
            company["reviewNote"] = note or "人工复核失效"
        elif result == "skipped":
            company["status"] = "review"

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("applied", counts)
print("review left", sum(1 for c in companies if c.get("status") == "review"))
