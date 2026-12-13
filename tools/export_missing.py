import csv
import json
from pathlib import Path

DATA = Path("data")
IMPORT = DATA / "import"
IMPORT.mkdir(parents=True, exist_ok=True)

companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
missing = [c for c in companies if not (c.get("careersUrl") or c.get("officialUrl"))]

fields = ["id", "name", "shortName", "ownership", "industry", "sourceLists", "officialWebsite", "careersUrl", "source", "note"]
with (IMPORT / "company_websites_template.csv").open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    for company in missing:
        writer.writerow({
            "id": company["id"],
            "name": company["name"],
            "shortName": company.get("shortName", ""),
            "ownership": company.get("ownership", ""),
            "industry": company.get("industry", ""),
            "sourceLists": "|".join(company.get("sourceLists", [])),
            "officialWebsite": "",
            "careersUrl": "",
            "source": "",
            "note": ""
        })

with (IMPORT / "missing_198.csv").open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=["id", "name", "shortName", "ownership", "industry", "sourceLists"])
    writer.writeheader()
    for company in missing:
        writer.writerow({
            "id": company["id"],
            "name": company["name"],
            "shortName": company.get("shortName", ""),
            "ownership": company.get("ownership", ""),
            "industry": company.get("industry", ""),
            "sourceLists": "|".join(company.get("sourceLists", []))
        })

print("missing", len(missing))
print("template", IMPORT / "company_websites_template.csv")
print("list", IMPORT / "missing_198.csv")
