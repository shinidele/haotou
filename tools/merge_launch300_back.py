import json
from collections import Counter
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
launch = json.loads((DATA / "launch300.json").read_text(encoding="utf-8"))
launch_by_id = {c["id"]: c for c in launch}

merged = 0
for company in companies:
    source = launch_by_id.get(company["id"])
    if not source:
        continue
    for field in ["careersUrl", "linkType", "intern", "autumn", "status", "lastVerifiedAt", "lastCheckedAt", "lastCheckStatus", "officialUrl", "sourceCompany"]:
        if field in source:
            company[field] = source[field]
    merged += 1

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
summary = {
    "total": len(companies),
    "byOwnership": dict(Counter(c["ownership"] for c in companies)),
    "withCareersUrl": sum(1 for c in companies if c.get("careersUrl")),
    "verified": sum(1 for c in companies if c.get("status") == "verified"),
    "review": sum(1 for c in companies if c.get("status") == "review"),
    "missing": sum(1 for c in companies if not c.get("careersUrl")),
    "merged": merged,
}
DATA.joinpath("coverage.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
