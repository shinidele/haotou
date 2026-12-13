import json
from collections import Counter, defaultdict
from pathlib import Path

entries = json.loads(Path("data/raw/job_radar_entries.json").read_text(encoding="utf-8"))
targets = json.loads(Path("data/raw/job_radar_targets.json").read_text(encoding="utf-8"))

print("targets", len(targets), "unique", len({t["name"] for t in targets}))
print("sectors", Counter(t["sector"] for t in targets).most_common(30))
print("project types", Counter(e["project_type"] for e in entries).most_common())
print("source types", Counter(e["source_type"] for e in entries).most_common())
print("unique groups", len({e["group_name"] for e in entries}))
print("unique companies", len({e["company"] for e in entries}))

# sample official entries per project type
seen = set()
for e in entries:
    key = (e["group_name"], e["project_type"])
    if key in seen:
        continue
    seen.add(key)
    if len(seen) > 40:
        break
    print("\n", e["group_name"], "|", e["company"], "|", e["project_type"], "|", e["apply_url"])

# targets by sector sample
print("\nTARGET SAMPLE")
for t in targets[:200]:
    print(t["name"], "|", t["sector"])
