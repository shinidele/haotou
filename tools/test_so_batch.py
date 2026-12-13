import json
import sys
import time
from pathlib import Path

sys.path.insert(0, "tools")
import so_homepage as so

companies = json.loads(Path("data/companies.json").read_text(encoding="utf-8"))
missing = [c for c in companies if not c.get("careersUrl") and c["ownership"] == "private"][:8]
for company in missing:
    query = company["shortName"] + " 官网"
    found = []
    for attempt in range(3):
        try:
            found = so.search_domains(query)
        except Exception as exc:
            found = []
        if found:
            break
        time.sleep(1.5)
    print(company["name"], "->", [(x["host"], x["title"][:30]) for x in found[:3]])
    time.sleep(1.5)
