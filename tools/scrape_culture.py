import json
import re
import urllib.request
from pathlib import Path
from pypdf import PdfReader
from io import BytesIO

URL = "https://www.chinanews.com.cn/fileftp/2024/03/2024-03-22/U1015P4T47D53833F24533DT20240326141346.pdf"
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
raw = urllib.request.urlopen(req, timeout=40).read()
Path("data/raw/culture_bases.pdf").write_bytes(raw)
reader = PdfReader(BytesIO(raw))
text = "\n".join(page.extract_text() or "" for page in reader.pages)
Path("data/raw/culture_bases.txt").write_text(text, encoding="utf-8")
print("pages", len(reader.pages), "chars", len(text))
print(text[:4000])
