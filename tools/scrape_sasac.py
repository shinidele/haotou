import json
import re
import urllib.request
from pathlib import Path
from lxml import html

URL = "http://www.sasac.gov.cn/n2588045/n27271785/n27271792/index.html"
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
raw = urllib.request.urlopen(req, timeout=30).read()
text = raw.decode("utf-8", errors="replace")
Path("data/raw/sasac.html").write_text(text, encoding="utf-8")
doc = html.fromstring(text)

rows = []
for tr in doc.xpath("//table//tr"):
    cells = tr.xpath("./td")
    if len(cells) < 3:
        continue
    # The table alternates: number, name, blank, number, name
    texts = [" ".join(c.itertext()).strip() for c in cells]
    # collect all (number, name, link) pairs from the row
    for i, cell in enumerate(cells):
        if not re.fullmatch(r"\d{1,3}", texts[i]):
            continue
        if i + 1 >= len(cells):
            continue
        name = texts[i + 1]
        if not name or name.isdigit():
            continue
        link = ""
        anchors = cells[i + 1].xpath(".//a/@href")
        if anchors:
            link = anchors[0]
        rows.append({"rank": int(texts[i]), "name": name, "officialUrl": link})

# dedupe by rank
by_rank = {}
for row in rows:
    by_rank[row["rank"]] = row
companies = [by_rank[k] for k in sorted(by_rank)]
Path("data/raw/sasac_central_soes.json").write_text(
    json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("count", len(companies))
for c in companies[:8]:
    print(c)
print("last", companies[-3:])
