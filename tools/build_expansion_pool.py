import json
import os
import sqlite3
import time
from pathlib import Path

import requests

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
have = {c["name"] for c in companies}
pool = json.loads((DATA / "raw" / "pool_v2_matched.json").read_text(encoding="utf-8"))
private = json.loads((DATA / "raw" / "private_top500.json").read_text(encoding="utf-8"))

candidates = {}
for item in pool:
    if item["name"] in have:
        continue
    candidates[item["name"]] = {
        "name": item["name"],
        "shortName": item.get("brandKey", ""),
        "ownership": item.get("ownership", "private"),
        "ownershipDetail": {"state": "央国企", "private": "私企", "foreign": "外企"}.get(item.get("ownership"), ""),
        "industry": item.get("industry") or "other",
        "sourceLists": item.get("sourceLists", []),
        "jobRadarMatches": item.get("jobRadarMatches", []),
        "careersUrl": item.get("careersUrl", ""),
        "linkType": item.get("linkType", ""),
        "officialUrl": item.get("officialUrl", ""),
        "origin": "pool",
    }
for item in private:
    name = item["name"]
    if name in have or name in candidates:
        continue
    candidates[name] = {
        "name": name,
        "shortName": "",
        "ownership": "private",
        "ownershipDetail": "私企",
        "industry": "other",
        "sourceLists": ["private_top500"],
        "jobRadarMatches": [],
        "careersUrl": "",
        "linkType": "",
        "officialUrl": "",
        "origin": "private500",
    }

# Job radar direct links for candidates that were not linked in the pool.
con = sqlite3.connect(DATA / "raw" / "calendar.db")
con.row_factory = sqlite3.Row
entries = list(con.execute("select company, apply_url, source_url, jd_url from entry"))
by = {}
for entry in entries:
    if entry["company"]:
        by.setdefault(entry["company"].strip(), []).append(entry)

for name, item in candidates.items():
    if item.get("careersUrl"):
        continue
    hits = []
    for key in [name, item.get("shortName") or ""]:
        if not key:
            continue
        for comp, rows in by.items():
            if comp == key or (len(key) >= 3 and (key in comp or comp in key)):
                hits.extend(rows)
    for row in hits:
        url = row["apply_url"] or row["source_url"] or row["jd_url"]
        if url:
            item["careersUrl"] = url
            item["linkType"] = "careers"
            break

# Use cached QCC official websites; query the rest.
TOKEN = os.environ.get("QCC_TOKEN", "")
if not TOKEN:
    raise SystemExit("QCC_TOKEN missing")
URL = "https://agent.qcc.com/mcp/company/stream"
cache_path = DATA / "raw" / "qcc_contact_cache.json"
cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
session = requests.Session()
request_id = 0


def parse_sse(text):
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return {}
    try:
        return json.loads(text[start:end + 1])
    except Exception:
        return {}


def rpc(payload):
    global request_id
    request_id += 1
    payload = dict(payload)
    payload["id"] = request_id
    response = session.post(URL, json=payload, headers={
        "Authorization": "Bearer " + TOKEN,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }, timeout=60)
    response.encoding = "utf-8"
    if "text/event-stream" in (response.headers.get("content-type") or ""):
        return parse_sse(response.text)
    return response.json() if response.text.strip() else {}


rpc({"jsonrpc": "2.0", "method": "initialize", "params": {
    "protocolVersion": "2025-06-18", "capabilities": {},
    "clientInfo": {"name": "haotou", "version": "1.0"}}})
rpc({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})


def official(name):
    data = cache.get(name)
    if not data:
        data = rpc({"jsonrpc": "2.0", "method": "tools/call", "params": {
            "name": "get_contact_info", "arguments": {"searchKey": name}}})
        cache[name] = data
        time.sleep(0.2)
    try:
        payload = json.loads(data["result"]["content"][0]["text"])
        for site in payload.get("联系方式信息", {}).get("网址", []):
            if site.get("是否是官网") == "是" and site.get("网址"):
                value = site["网址"].strip()
                return value if value.startswith("http") else "https://" + value
    except Exception:
        return ""
    return ""


for index, item in enumerate(candidates.values(), start=1):
    if not item.get("officialUrl"):
        item["officialUrl"] = official(item["name"])
    if index % 25 == 0:
        print("qcc", index, "/", len(candidates), flush=True)

(DATA / "expansion_candidates.json").write_text(json.dumps(list(candidates.values()), ensure_ascii=False, indent=2), encoding="utf-8")
cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
print("candidates", len(candidates), "official", sum(1 for c in candidates.values() if c.get("officialUrl")), "careers", sum(1 for c in candidates.values() if c.get("careersUrl")))
