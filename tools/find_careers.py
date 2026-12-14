import json
import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
home = [c for c in companies if c.get("linkType") == "official_home"]
con = sqlite3.connect(DATA / "raw" / "calendar.db")
con.row_factory = sqlite3.Row
entries = list(con.execute("select company, apply_url, source_url, jd_url, source_name from entry"))

ATS = ("mokahr.com", "zhiye.com", "hotjob.cn", "feishu.cn", "mioffice.cn", "italent.cn", "beisen.com", "dayee.com")
THIRD = ("job.zzu.edu.cn", "job.xidian.edu.cn", "career.nankai.edu.cn", "iguopin.com", "51job.com", "zhaopin.com", "liepin.com", "jobui.com")
JOBS = re.compile(r"招聘|职位|岗位|投递|网申|校园招聘|社会招聘|实习|career|jobs?|join\s*us|recruit", re.I)
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


def host(url):
    try:
        return (urlparse(url).hostname or "").lower().replace("www.", "")
    except Exception:
        return ""


def official_host(url):
    return host(url or "")


def same_site(url, official):
    h = host(url)
    o = official_host(official)
    if not h or not o:
        return False
    if h == o or h.endswith("." + o) or o.endswith("." + h):
        return True
    return any(part in h for part in ATS)


def get(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=10, allow_redirects=True)
        return response
    except Exception:
        return None


def extract_links(base, html):
    links = []
    for match in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        href, text = match.group(1), re.sub(r"<[^>]+>", " ", match.group(2))
        text = re.sub(r"\s+", " ", text).strip()
        if re.search(r"招聘|人才|加入我们|校园|实习|career|jobs?|join|recruit|zhaopin", text + " " + href, re.I):
            if href.startswith(("javascript:", "#", "mailto:")):
                continue
            links.append(urljoin(base, href))
    return links


COMMON_PATHS = [
    "/careers", "/career", "/jobs", "/job", "/join", "/join-us", "/zhaopin", "/talent",
    "/recruit", "/hr", "/campus", "/rczp", "/zp", "/job/index.html", "/careers/",
    "/about/careers", "/en/careers", "/company/careers",
]


def radar_urls(company):
    keys = {company["name"], company.get("shortName") or ""}
    urls = []
    for entry in entries:
        comp = (entry["company"] or "").strip()
        if not comp:
            continue
        if comp in keys or any(len(key) >= 3 and (key in comp or comp in key) for key in keys):
            url = entry["apply_url"] or entry["source_url"] or entry["jd_url"]
            if url and url not in urls:
                urls.append(url)
    return urls


def inspect_candidate(company, url):
    if not url or not url.startswith(("http://", "https://")):
        return None
    if any(part in host(url) for part in THIRD):
        return None
    if not same_site(url, company.get("officialUrl", "")):
        return None
    response = get(url)
    if response is None or response.status_code != 200:
        return None
    response.encoding = response.apparent_encoding or "utf-8"
    text = response.text[:250000]
    title = ""
    match = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
    if match:
        title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", match.group(1))).strip()[:160]
    keywords = JOBS.findall(text)
    if not keywords:
        return None
    # A pure "人才理念" page is not a job entry.
    if "人才理念" in text[:5000] and not re.search(r"校园招聘|社会招聘|职位|岗位|投递|网申|实习", text, re.I):
        return None
    if host(response.url) == official_host(company.get("officialUrl", "")) and response.url.rstrip("/") == company.get("officialUrl", "").rstrip("/"):
        return None
    return {
        "url": response.url,
        "title": title,
        "status": response.status_code,
        "keywords": list(dict.fromkeys(keywords))[:5],
    }


def process(company):
    radar = radar_urls(company)
    official = company.get("officialUrl", "")
    homepage = get(official) if official else None
    candidates = []
    if homepage is not None:
        homepage.encoding = homepage.apparent_encoding or "utf-8"
        candidates.extend(extract_links(homepage.url, homepage.text[:300000]))
    candidates.extend(urljoin(official + "/", path) for path in COMMON_PATHS if official)
    candidates.extend(radar)
    seen = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        found = inspect_candidate(company, candidate)
        if found:
            return company["name"], found, "homepage/radar"
        if len(seen) >= 18:
            break
    return company["name"], None, ""


if __name__ == "__main__":
    results = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(process, company): company for company in home}
        for index, future in enumerate(as_completed(futures), start=1):
            name, found, source = future.result()
            results[name] = {"result": found, "source": source}
            if index % 10 == 0:
                print("checked", index, "/", len(home), flush=True)
    (DATA / "careers_upgrade.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    found = sum(1 for value in results.values() if value["result"])
    print("found", found, "of", len(home))
    for name, value in list(results.items())[:80]:
        if value["result"]:
            print(name, "->", value["result"]["url"])
