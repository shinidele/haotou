import json
import re
import urllib.request
from pathlib import Path
from lxml import html

URL = "https://www.ahchanye.com/cyxt/58214.html"
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
raw = urllib.request.urlopen(req, timeout=40).read()
text = raw.decode("utf-8", "replace")
Path("data/raw/private500.html").write_text(text, encoding="utf-8")
doc = html.fromstring(text)

rows = []
for tr in doc.xpath("//table//tr"):
    cells = [" ".join(c.itertext()).strip() for c in tr.xpath("./td")]
    if len(cells) < 4:
        continue
    if not re.fullmatch(r"\d{1,3}", cells[0]):
        continue
    rank = int(cells[0])
    name = re.sub(r"\s+", "", cells[1])
    province = re.sub(r"\s+", "", cells[2])
    revenue = cells[3]
    if 1 <= rank <= 500 and name:
        rows.append({"rank": rank, "name": name, "province": province, "revenue": revenue})

by_rank = {row["rank"]: row for row in rows}
companies = [by_rank[k] for k in sorted(by_rank)]
Path("data/raw/private_top500.json").write_text(
    json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("count", len(companies))
print("first", companies[:5])
print("last", companies[-5:])
