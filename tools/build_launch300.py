import json
from collections import Counter
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
manual = json.loads((DATA / "manual_homepages.json").read_text(encoding="utf-8"))

added = 0
for company in companies:
    if company.get("careersUrl") or company.get("officialUrl"):
        continue
    url = manual.get(company["name"])
    if url:
        company["careersUrl"] = url
        company["linkType"] = "official_home"
        company["status"] = "linked"
        company["linkEvidence"] = {"source": "manual", "matched": company["name"]}
        added += 1

with_url = [c for c in companies if c.get("careersUrl") or c.get("officialUrl")]
verified = [c for c in with_url if c.get("status") == "verified"]
linked = [c for c in with_url if c.get("status") == "linked"]
review = [c for c in with_url if c.get("status") == "review"]
ordered = verified + linked + review
selected = ordered[:300]

# keep a balanced mix if possible: all selected already include state/private/foreign
DATA.joinpath("launch300.json").write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8")
summary = {
    "total": len(selected),
    "byOwnership": dict(Counter(c["ownership"] for c in selected)),
    "byIndustry": dict(Counter(c["industry"] for c in selected)),
    "verified": sum(1 for c in selected if c.get("status") == "verified"),
    "review": sum(1 for c in selected if c.get("status") == "review"),
    "linked": sum(1 for c in selected if c.get("status") == "linked"),
    "careers": sum(1 for c in selected if c.get("linkType") == "careers"),
    "officialHome": sum(1 for c in selected if c.get("linkType") == "official_home"),
    "autumn": sum(1 for c in selected if c.get("autumn")),
    "intern": sum(1 for c in selected if c.get("intern")),
    "addedManual": added,
    "note": "首批 300 家：优先保留已核验和有官方入口的公司；剩余 200 家继续补链接后滚动上线。"
}
DATA.joinpath("launch300_coverage.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
