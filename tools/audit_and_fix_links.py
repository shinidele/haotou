import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import requests

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"
TODAY = date.today().isoformat()


def probe(url):
    last = None
    for _ in range(2):
        try:
            response = requests.get(url, headers={"User-Agent": UA}, timeout=12, allow_redirects=True)
            return response.status_code, response.url, None
        except Exception as exc:
            last = str(exc)
    return -1, url, last


# 1. Upgrade http:// to https:// only when the HTTPS endpoint answers successfully.
http_before = [c for c in companies if str(c.get("careersUrl", "")).startswith("http://")]
upgrades = []
for company in http_before:
    https_url = "https://" + company["careersUrl"][len("http://"):]
    code, final, error = probe(https_url)
    if 200 <= code < 400:
        company["careersUrl"] = https_url
        company["status"] = "verified"
        company["lastCheckStatus"] = code
        company["lastCheckedAt"] = TODAY
        company["lastVerifiedAt"] = TODAY
        upgrades.append((company["name"], company["careersUrl"], code))

# 2. Recheck all non-verified direct links and mark only HTTP-successful ones verified.
pending = [c for c in companies if c.get("status") != "verified"]
results = []
with ThreadPoolExecutor(max_workers=10) as executor:
    futures = {executor.submit(probe, c.get("careersUrl", "")): c for c in pending}
    for future in as_completed(futures):
        company = futures[future]
        code, final, error = future.result()
        results.append((company, code, final, error))
        company["lastCheckStatus"] = code
        company["lastCheckedAt"] = TODAY
        if 200 <= code < 400:
            company["status"] = "verified"
            company["lastVerifiedAt"] = TODAY

hard_fail = [(c["name"], c["careersUrl"], code) for c, code, _, _ in results if code in {404, 410}]
summary = {
    "checked_pending": len(pending),
    "http_before": len(http_before),
    "https_upgraded": len(upgrades),
    "status": dict(Counter(c.get("status") for c in companies)),
    "check_status": dict(Counter(c.get("lastCheckStatus") for c in companies)),
    "hard_fail": hard_fail,
    "https_upgrades": upgrades,
}
DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
DATA.joinpath("link_audit_report.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
