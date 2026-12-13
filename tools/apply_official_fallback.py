import json
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
added = 0
for company in companies:
    if not company.get("careersUrl") and company.get("officialUrl"):
        company["careersUrl"] = company["officialUrl"]
        company["linkType"] = "official_home"
        company["status"] = "linked"
        added += 1
DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("fallback added", added, "with careers", sum(1 for c in companies if c.get("careersUrl")))
