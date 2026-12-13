import json
import os
import re
import time
from pathlib import Path

import requests

DATA = Path("data")
TOKEN = os.environ.get("QCC_TOKEN", "")
URL = "https://agent.qcc.com/mcp/company/stream"
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
review = [c for c in companies if c.get("status") == "review"]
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
    response = session.post(
        URL,
        json=payload,
        headers={
            "Authorization": "Bearer " + TOKEN,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
        timeout=60,
    )
    response.encoding = "utf-8"
    if "text/event-stream" in (response.headers.get("content-type") or ""):
        return parse_sse(response.text)
    return response.json() if response.text.strip() else {}


rpc({
    "jsonrpc": "2.0",
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "haotou", "version": "1.0"},
    },
})
rpc({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})


def official_for(name):
    data = cache.get(name)
    if not data:
        data = rpc({
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {"name": "get_contact_info", "arguments": {"searchKey": name}},
        })
        cache[name] = data
        time.sleep(0.25)
    try:
        content = data["result"]["content"][0]["text"]
        payload = json.loads(content)
        sites = payload.get("联系方式信息", {}).get("网址", [])
        for site in sites:
            if site.get("是否是官网") == "是" and site.get("网址"):
                url = site["网址"].strip()
                return url if url.startswith("http") else "https://" + url
    except Exception:
        return None
    return None


result = {}
for index, company in enumerate(review, start=1):
    result[company["name"]] = official_for(company["name"])
    print(index, company["name"], "->", result[company["name"]], flush=True)

(DATA / "qcc_review_official.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
print("with official", sum(1 for value in result.values() if value))
