import json
import os
import re
import sys
import time
import urllib.parse
from datetime import date
from pathlib import Path

import requests

DATA = Path("data")
COMPANIES_PATH = DATA / "companies.json"
CACHE_PATH = DATA / "raw" / "qcc_contact_cache.json"
URL = "https://agent.qcc.com/mcp/company/stream"
TOKEN = os.environ.get("QCC_TOKEN", "")
if not TOKEN:
    raise SystemExit("QCC_TOKEN missing")

cache = json.loads(CACHE_PATH.read_text(encoding="utf-8")) if CACHE_PATH.exists() else {}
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
    headers = {
        "Authorization": "Bearer " + TOKEN,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    response = session.post(URL, json=payload, headers=headers, timeout=60)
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


def call_tool(name, arguments):
    return rpc({
        "jsonrpc": "2.0",
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments},
    })


def contact(name):
    if name in cache:
        return cache[name]
    result = call_tool("get_contact_info", {"searchKey": name})
    cache[name] = result
    return result


def parse_contact(result):
    try:
        content = result["result"]["content"][0]["text"]
        data = json.loads(content)
    except Exception:
        return [], None
    contact_info = data.get("联系方式信息") or {}
    websites = contact_info.get("网址") or []
    official = []
    for site in websites:
        url = (site.get("网址") or "").strip()
        if not url:
            continue
        if not url.startswith("http"):
            url = "https://" + url
        if site.get("是否是官网") == "是":
            official.append(url)
    return official, data


def find_career_link(web):
    try:
        response = session.get(web, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        response.encoding = "utf-8"
        html = response.text
    except Exception:
        return ""
    for match in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        href, text = match.group(1), re.sub(r"<[^>]+>", "", match.group(2))
        if re.search(r"招聘|人才|加入我们|career|job|join|zhaopin|recruit", text + " " + href, re.I):
            return urllib.parse.urljoin(web, href)
    return ""


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    companies = json.loads(COMPANIES_PATH.read_text(encoding="utf-8"))
    todo = [c for c in companies if not (c.get("careersUrl") or c.get("officialUrl"))]
    if limit:
        todo = todo[:limit]
    print("todo", len(todo))
    for index, company in enumerate(todo, start=1):
        try:
            result = contact(company["name"])
            sites, data = parse_contact(result)
        except Exception as exc:
            print(index, company["name"], "ERROR", exc)
            continue
        if not sites:
            print(index, company["name"], "no official website")
            continue
        official = sites[0]
        company["officialUrl"] = official
        career = find_career_link(official)
        if career:
            company["careersUrl"] = career
            company["linkType"] = "careers"
            try:
                page = session.get(career, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
                page.encoding = "utf-8"
                text = page.text[:200000]
                company["intern"] = bool(re.search(r"实习|intern", text, re.I))
                company["autumn"] = bool(re.search(r"校园招聘|校招|秋招|应届", text, re.I))
            except Exception:
                company["intern"] = None
                company["autumn"] = None
        else:
            company["careersUrl"] = official
            company["linkType"] = "official_home"
            company["intern"] = None
            company["autumn"] = None
        company["status"] = "linked"
        company["lastVerifiedAt"] = date.today().isoformat()
        company["importSource"] = "qcc_mcp"
        print(index, company["name"], "->", company["careersUrl"], company["linkType"])
        if index % 5 == 0:
            COMPANIES_PATH.write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
            CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(0.2)
    COMPANIES_PATH.write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
    CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
