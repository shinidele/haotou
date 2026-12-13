import json
import sys
import urllib.parse
import urllib.request

from lxml import html

query = sys.argv[1] if len(sys.argv) > 1 else "荣盛控股 招聘"
url = "https://www.so.com/s?q=" + urllib.parse.quote(query)
req = urllib.request.Request(url, headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9",
})
response = urllib.request.urlopen(req, timeout=30)
text = response.read().decode("utf-8", "replace")
doc = html.fromstring(text)
results = []
for h3 in doc.xpath("//h3"):
    a = h3.xpath(".//a")
    if not a:
        continue
    link = a[0]
    href = link.get("href") or ""
    # 360 uses redirect links like /link?url=...
    title = " ".join(link.itertext()).strip()
    parent_text = " ".join(h3.getparent().itertext()).strip()
    results.append({"title": title, "url": href, "snippet": parent_text[:300]})
print(json.dumps({"query": query, "count": len(results), "results": results[:10]}, ensure_ascii=False, indent=2))
