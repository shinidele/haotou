import json
from collections import Counter
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
summary = {
    "total": len(companies),
    "byOwnership": dict(Counter(c["ownership"] for c in companies)),
    "byIndustry": dict(Counter(c["industry"] for c in companies)),
    "withCareersUrl": sum(1 for c in companies if c.get("careersUrl")),
    "withOfficialUrl": sum(1 for c in companies if c.get("officialUrl")),
    "verified": sum(1 for c in companies if c.get("status") == "verified"),
    "review": sum(1 for c in companies if c.get("status") == "review"),
    "candidate": sum(1 for c in companies if c.get("status") == "candidate"),
    "autumn": sum(1 for c in companies if c.get("autumn")),
    "intern": sum(1 for c in companies if c.get("intern")),
    "directRate": round(sum(1 for c in companies if c.get("linkType") == "careers") / len(companies), 4),
    "target": 500,
    "note": "500 家已选入；166 家链接通过 HTTP 核验；其余待补链接/人工复核。"
}
DATA.joinpath("coverage.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
