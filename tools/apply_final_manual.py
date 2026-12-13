import json
from datetime import date
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
mapping = json.loads((DATA / "final_manual_links.json").read_text(encoding="utf-8"))
added = 0
for company in companies:
    if company.get("careersUrl") or company.get("officialUrl"):
        continue
    item = mapping.get(company["name"])
    if not item:
        continue
    company["officialUrl"] = item["url"]
    company["careersUrl"] = item["url"]
    company["linkType"] = item.get("type", "official_home")
    company["status"] = "linked"
    company["lastVerifiedAt"] = date.today().isoformat()
    company["importSource"] = "manual_final"
    added += 1

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("added", added, "union", sum(1 for c in companies if c.get("careersUrl") or c.get("officialUrl")), "missing", sum(1 for c in companies if not (c.get("careersUrl") or c.get("officialUrl"))))
