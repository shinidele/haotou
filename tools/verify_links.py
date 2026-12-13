import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"


def check(company):
    url = company.get("careersUrl") or company.get("officialUrl")
    if not url:
        return company["id"], {"ok": False, "status": None, "error": "no url"}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9"})
        response = urllib.request.urlopen(req, timeout=15)
        status = response.status
        final = response.geturl()
        response.close()
        return company["id"], {"ok": 200 <= status < 400, "status": status, "final": final, "error": None}
    except urllib.error.HTTPError as exc:
        return company["id"], {"ok": False, "status": exc.code, "final": url, "error": str(exc)}
    except Exception as exc:
        return company["id"], {"ok": False, "status": None, "final": url, "error": str(exc)}


results = {}
with ThreadPoolExecutor(max_workers=8) as executor:
    futures = {executor.submit(check, company): company for company in companies if company.get("careersUrl") or company.get("officialUrl")}
    for future in as_completed(futures):
        cid, result = future.result()
        results[cid] = result

checked_at = datetime.now(timezone.utc).isoformat()
ok = 0
for company in companies:
    result = results.get(company["id"])
    if not result:
        continue
    company["lastCheckedAt"] = checked_at
    company["lastCheckStatus"] = result.get("status")
    if result.get("ok"):
        company["status"] = "verified"
        company["lastVerifiedAt"] = checked_at[:10]
        ok += 1
    else:
        company["status"] = "review"

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
DATA.joinpath("link_check.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print("checked", len(results), "ok", ok, "failed", len(results) - ok)
