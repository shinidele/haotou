import json
import sys
import urllib.parse
import urllib.request

from lxml import html

query = sys.argv[1] if len(sys.argv) > 1 else "中国核工业集团 招聘官网"
url = "https://cn.bing.com/search?q=" + urllib.parse.quote(query) + "&mkt=zh-CN&setlang=zh-CN"
req = urllib.request.Request(url, headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9",
})
response = urllib.request.urlopen(req, timeout=30)
text = response.read().decode("utf-8", "replace")
doc = html.fromstring(text)
results = []
for li in doc.xpath('//li[contains(@class,"b_algo")]'):
    anchors = li.xpath(".//h2/a")
    if not anchors:
        continue
    a = anchors[0]
    results.append({
        "title": " ".join(a.itertext()).strip(),
        "url": a.get("href"),
        "cite": " ".join(li.xpath("string(.//cite)").split()),
        "snippet": " ".join(li.xpath("string(.//p)").split()),
    })
print(json.dumps({"query": query, "count": len(results), "results": results[:8]}, ensure_ascii=False, indent=2))
