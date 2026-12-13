import json
from collections import Counter
from pathlib import Path

rows = json.loads(Path("data/raw/candidates_merged.json").read_text(encoding="utf-8"))

detail = {
    "state": "央国企",
    "private": "私企",
    "foreign": "外企",
}
for index, row in enumerate(rows, start=1):
    row.pop("_radarMatches", None)
    row["id"] = f"c{index:03d}"
    row["ownershipDetail"] = detail.get(row["ownership"], "待核验")
    row["industry"] = row.get("industry") or "other"
    row["careersUrl"] = ""
    row["linkType"] = "unverified"
    row["intern"] = None
    row["autumn"] = None
    row["lastVerifiedAt"] = None
    row["status"] = "candidate"

Path("data/candidates.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

summary = {
    "total": len(rows),
    "byOwnership": dict(Counter(r["ownership"] for r in rows)),
    "bySource": dict(Counter(s for r in rows for s in r["sourceLists"])),
    "byIndustry": dict(Counter(r["industry"] for r in rows)),
    "withOfficialUrl": sum(1 for r in rows if r["officialUrl"]),
    "published": 0,
    "target": 500,
    "note": "候选池 570；完成链接核验后发布 500 家。"
}
Path("data/coverage.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
