import json
import re
import urllib.request
from pathlib import Path
from pypdf import PdfReader
from io import BytesIO

URL = "https://www.ndrc.gov.cn/xxgk/zcfb/tz/202107/P020210723573183972856.pdf"
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
raw = urllib.request.urlopen(req, timeout=30).read()
Path("data/raw/ndrc_industry_education.pdf").write_bytes(raw)
reader = PdfReader(BytesIO(raw))
text = "\n".join(page.extract_text() or "" for page in reader.pages)
Path("data/raw/ndrc_industry_education.txt").write_text(text, encoding="utf-8")
print(text[:3000])
print("pages", len(reader.pages), "chars", len(text))
