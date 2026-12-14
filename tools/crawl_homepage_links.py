import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
rx = re.compile(r"(career|job|zhaopin|talent|campus|recruit|apply|zhiye|mokahr|hotjob|feishu|iguopin|join|hr\.)", re.I)
bad = [x for x in companies if re.match(r"^https?://[^/]+/?$", x.get("careersUrl") or "") and not rx.search(x["careersUrl"])]
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}
JOBS = re.compile(r"招聘|人才招聘|加入我们|校园招聘|社会招聘|职位|岗位|career|jobs?|join\s*us|recruit|zhaopin", re.I)


def host(url):
    try:
        return (urlparse(url).hostname or "").lower().replace("www.", "")
    except Exception:
        return ""


def crawl(company):
    url = company["careersUrl"]
    try:
        response = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True)
        response.encoding = response.apparent_encoding or "utf-8"
        html = response.text[:600000]
    except Exception as exc:
        return company["name"], [], str(exc)[:80]
    base_host = host(response.url)
    found = []
    for match in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        href, text = match.group(1), re.sub(r"<[^>]+>", " ", match.group(2))
        text = re.sub(r"\s+", " ", text).strip()
        if not (JOBS.search(text + " " + href) or re.search(r"(career|job|zhaopin|recruit|talent|join|rczp|zp)", href, re.I)):
            continue
        target = urljoin(response.url, href)
        if target.startswith(("javascript:", "#", "mailto:")):
            continue
        target_host = host(target)
        if target_host and (target_host == base_host or target_host.endswith("." + base_host) or any(x in target_host for x in ("zhiye.com", "mokahr.com", "hotjob.cn", "feishu.cn", "mioffice.cn", "italent.cn"))):
            found.append(target)
    return company["name"], list(dict.fromkeys(found))[:8], ""


results = {}
with ThreadPoolExecutor(max_workers=6) as pool:
    futures = [pool.submit(crawl, company) for company in bad]
    for future in as_completed(futures):
        name, urls, error = future.result()
        results[name] = urls
        print(name, "|", error, "|", urls[:4])

(DATA / "homepage_crawl_links.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print("companies", len(results), "with candidates", sum(1 for u in results.values() if u))
