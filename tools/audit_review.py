import csv
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import requests

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
reviews = [c for c in companies if c.get("status") == "review"]

UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}
KEYWORDS = re.compile(r"招聘|人才|加入我们|校园|实习|秋招|career|jobs?|join|recruit|zhaopin", re.I)
ATS = ("mokahr.com", "zhiye.com", "hotjob.cn", "moka.com", "feishu.cn", "italent.cn", "beisen.com", "dayee.com")


def domain(url):
    try:
        host = urlparse(url).hostname or ""
        return host.lower().lstrip(".")
    except Exception:
        return ""


def same_official(host, official):
    if not host or not official:
        return False
    host = host.replace("www.", "")
    official = official.replace("www.", "")
    return host == official or host.endswith("." + official) or official.endswith("." + host)


def get(url):
    started = time.time()
    try:
        response = requests.get(url, headers=UA, timeout=18, allow_redirects=True, verify=True)
        response.encoding = response.apparent_encoding or "utf-8"
        text = response.text[:300000]
        title = ""
        match = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
        if match:
            title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", match.group(1))).strip()[:160]
        return {
            "status": response.status_code,
            "final_url": response.url,
            "title": title,
            "keywords": bool(KEYWORDS.search(text)),
            "length": len(text),
            "error": "",
            "elapsed": round(time.time() - started, 2),
        }
    except Exception as exc:
        return {
            "status": None,
            "final_url": url,
            "title": "",
            "keywords": False,
            "length": 0,
            "error": str(exc)[:180],
            "elapsed": round(time.time() - started, 2),
        }


rows = []
for index, company in enumerate(reviews, start=1):
    url = company.get("careersUrl") or company.get("officialUrl") or ""
    official = company.get("officialUrl") or ""
    result = get(url)
    host = domain(result["final_url"])
    official_host = domain(official)
    is_official = same_official(host, official_host) or any(part in host for part in ATS)
    status = result["status"]
    if status == 200 and result["keywords"] and is_official:
        auto = "verified"
        reason = "200 + 招聘关键词 + 官方域名/ATS"
    elif status == 200 and is_official:
        auto = "official_home"
        reason = "200 + 官方域名，但未识别招聘关键词"
    elif status in (403, 406, 412, 429, 521, 503):
        auto = "manual"
        reason = "反爬/限流，需浏览器确认"
    elif status in (404, 410, 468, 522, 523, 524):
        fallback = get(official) if official and official != url else None
        if fallback and fallback["status"] == 200:
            auto = "official_home"
            reason = "当前页失效，官网首页可用"
            result["fallback"] = fallback
        else:
            auto = "broken"
            reason = "当前页失效，官网也未能确认"
    elif status in (301, 302, 307, 308):
        auto = "manual" if not is_official else ("verified" if result["keywords"] else "official_home")
        reason = "跳转后按最终页判断"
    else:
        auto = "manual"
        reason = result["error"] or ("HTTP " + str(status) if status else "无响应")
    rows.append({
        "id": company["id"],
        "name": company["name"],
        "shortName": company.get("shortName", ""),
        "ownership": company.get("ownership", ""),
        "industry": company.get("industry", ""),
        "url": url,
        "officialUrl": official,
        "linkType": company.get("linkType", ""),
        "status": status if status is not None else "",
        "final_url": result["final_url"],
        "title": result["title"],
        "keywords": "yes" if result["keywords"] else "no",
        "is_official": "yes" if is_official else "no",
        "auto_result": auto,
        "reason": reason,
        "error": result["error"],
    })
    if index % 10 == 0:
        print("checked", index, "/", len(reviews), flush=True)

DATA.joinpath("review_auto.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
fields = list(rows[0].keys()) if rows else []
with DATA.joinpath("review_auto.csv").open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

from collections import Counter
print(Counter(row["auto_result"] for row in rows))
print("written", DATA / "review_auto.csv")
