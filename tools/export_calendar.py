import json
import sqlite3
from pathlib import Path

conn = sqlite3.connect("data/raw/calendar.db")
conn.row_factory = sqlite3.Row

targets = [dict(row) for row in conn.execute("select * from target order by name")]
entries = [dict(row) for row in conn.execute(
    "select id, group_name, company, product, grad_year, project_type, tracks, cities, apply_url, source_type, source_name, source_url, as_of, jd_status, open_jobs from entry order by group_name, project_type"
)]
checks = [dict(row) for row in conn.execute("select * from link_check order by checked_at desc")]

Path("data/raw").mkdir(parents=True, exist_ok=True)
Path("data/raw/job_radar_targets.json").write_text(json.dumps(targets, ensure_ascii=False, indent=2), encoding="utf-8")
Path("data/raw/job_radar_entries.json").write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
Path("data/raw/job_radar_checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8")

print("targets", len(targets), "entries", len(entries), "checks", len(checks))
print("target sectors", sorted({t["sector"] for t in targets}))
print("project types", sorted({e["project_type"] for e in entries if e["project_type"]}))
print("first targets", [t["name"] for t in targets[:20]])
