import json
from pathlib import Path

rows = json.loads(Path("data/raw/pool_v2_matched.json").read_text(encoding="utf-8"))
for index, row in enumerate(rows, start=1):
    row["id"] = f"p{index:03d}"
    row["ownershipDetail"] = {"state": "央国企", "private": "私企", "foreign": "外企"}.get(row["ownership"], "待核验")
    row["status"] = "candidate"
    row["lastVerifiedAt"] = None
Path("data/pool.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
print("pool", len(rows))
