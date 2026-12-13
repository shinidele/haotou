import json
import re
import urllib.request
from pathlib import Path
from lxml import html

URLS = {
    "first": "https://ltfzs.mofcom.gov.cn/gylcxyyy/zcfb/art/2021/art_056e390085de43628abb41125e568c25.html",
    "third": "http://chinawuliu.com.cn/lhhzq/202403/25/628522.shtml",
}

all_rows = []
for key, url in URLS.items():
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        raw = urllib.request.urlopen(req, timeout=30).read()
    except Exception as exc:
        print("FAIL", key, exc)
        continue
    text = raw.decode("utf-8", errors="replace")
    Path(f"data/raw/supply_{key}.html").write_text(text, encoding="utf-8")
    doc = html.fromstring(text)
    print("\n==", key, "==")
    print("title", doc.xpath("string(//title)")[:100])
    tables = doc.xpath("//table")
    print("tables", len(tables))
    for table in tables:
        for tr in table.xpath(".//tr"):
            cells = [" ".join(c.itertext()).strip() for c in tr.xpath("./td|./th")]
            if not cells:
                continue
            if any("公司" in c or "集团" in c or "企业" in c for c in cells):
                print(cells)
                all_rows.append({"batch": key, "cells": cells})

Path("data/raw/mofcom_supply_rows.json").write_text(
    json.dumps(all_rows, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("rows", len(all_rows))
