import csv
import json
import re
from datetime import date
from pathlib import Path

DATA = Path("data")
INPUT = Path("data/import/company_websites_template.csv")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
by_id = {c["id"]: c for c in companies}
by_name = {c["name"]: c for c in companies}

updated = 0
skipped = 0
with INPUT.open("r", encoding="utf-8-sig", newline="") as handle:
    for row in csv.DictReader(handle):
        company = by_id.get((row.get("id") or "").strip()) or by_name.get((row.get("name") or "").strip())
        if not company:
            skipped += 1
            continue
        official = (row.get("officialWebsite") or "").strip()
        careers = (row.get("careersUrl") or "").strip()
        if official and not re.match(r"^https?://", official):
            official = "https://" + official
        if careers and not re.match(r"^https?://", careers):
            careers = "https://" + careers
        if not official and not careers:
            skipped += 1
            continue
        company["officialUrl"] = official or company.get("officialUrl", "")
        if careers:
            company["careersUrl"] = careers
            company["linkType"] = "careers"
        else:
            company["careersUrl"] = official
            company["linkType"] = "official_home"
        company["status"] = "linked"
        company["lastVerifiedAt"] = date.today().isoformat()
        company["importSource"] = row.get("source") or "enterprise_csv"
        company["importNote"] = row.get("note") or ""
        updated += 1

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("updated", updated, "skipped", skipped)
print("with entry", sum(1 for c in companies if c.get("careersUrl") or c.get("officialUrl")))
print("missing", sum(1 for c in companies if not (c.get("careersUrl") or c.get("officialUrl"))))
