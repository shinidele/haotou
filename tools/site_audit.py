import json
import re
from pathlib import Path
from urllib.parse import urlparse

import requests

BASE = "https://haotou.pages.dev"
paths = ["/", "/privacy", "/sources", "/robots.txt", "/sitemap.xml"]
headers = {"User-Agent": "Mozilla/5.0"}
pages = {}
for path in paths:
    response = requests.get(BASE + path, headers=headers, timeout=25)
    pages[path] = response
    print(path, response.status_code, response.headers.get("content-type"))

home = pages["/"].text
print("lang", re.search(r'<html[^>]+lang="([^"]+)"', home).group(1) if re.search(r'<html[^>]+lang="([^"]+)"', home) else None)
print("title", re.search(r"<title>(.*?)</title>", home, re.S).group(1) if re.search(r"<title>(.*?)</title>", home, re.S) else None)
print("description", bool(re.search(r'<meta name="description"', home)))
print("canonical", re.search(r'<link rel="canonical" href="([^"]+)"', home).group(1) if re.search(r'<link rel="canonical" href="([^"]+)"', home) else None)
print("og:image", bool(re.search(r'<meta property="og:image"', home)))
print("h1_count", len(re.findall(r"<h1\b", home)))
ids = re.findall(r'\bid="([^"]+)"', home)
print("duplicate_ids", sorted({x for x in ids if ids.count(x) > 1}))
print("viewport", bool(re.search(r'<meta name="viewport"', home)))
print("target_blank_without_rel", len(re.findall(r'<a\b(?=[^>]*target="_blank")(?![^>]*\brel=)[^>]*>', home)))

anchors = re.findall(r'<a\b[^>]*href="([^"]+)"', home)
internal = sorted({url for url in anchors if url.startswith("/") and not url.startswith("//")})
print("internal_links", len(internal), internal[:30])
for url in internal:
    try:
        r = requests.get(BASE + url, headers=headers, timeout=15, allow_redirects=True)
        print("  internal", url, r.status_code, r.headers.get("content-type"))
    except Exception as exc:
        print("  internal", url, "ERR", str(exc)[:80])

assets = re.findall(r'(?:src|href)="([^"]*(?:assets/|favicon)[^"]*)"', home)
print("asset_refs", assets)
for asset in assets:
    url = ("https://haotou.pages.dev" + asset) if asset.startswith("/") else ("https://haotou.pages.dev/" + asset)
    try:
        r = requests.get(url, headers=headers, timeout=20)
        print("  asset", asset, r.status_code, r.headers.get("cache-control"), r.headers.get("content-type"))
    except Exception as exc:
        print("  asset", asset, "ERR", str(exc)[:80])

headers_to_check = ["strict-transport-security", "content-security-policy", "x-frame-options", "x-content-type-options", "referrer-policy", "permissions-policy"]
root_headers = pages["/"].headers
for key in headers_to_check:
    print("header", key, root_headers.get(key))

unknown = requests.get(BASE + "/this-does-not-exist", headers=headers, timeout=20)
print("unknown_path", unknown.status_code, "custom_404", "这个入口不存在" in unknown.text)

data = json.loads(Path("data/companies.json").read_text(encoding="utf-8"))
print("data", len(data), "careers", sum(1 for c in data if c.get("linkType") == "careers"))
print("data_empty", sum(1 for c in data if not c.get("careersUrl")))
print("data_http", sum(1 for c in data if str(c.get("careersUrl", "")).startswith("http://")))
