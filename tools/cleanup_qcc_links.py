import json
import re
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
BAD = ["javascript:", ".网址", "mp.weixin.qq.com", "so.com", "baidu.com", "zhihu.com", "jobui.com", "gaoxiaojob.com"]
cleared = 0
fixed = 0

for company in companies:
    url = company.get("careersUrl") or ""
    official = company.get("officialUrl") or ""
    bad_career = any(part in url for part in BAD) or "\\" in url or re.match(r"^https?://\d+\.\d+\.\d+\.\d+", url)
    bad_official = any(part in official for part in BAD) or "\\" in official or re.match(r"^https?://\d+\.\d+\.\d+\.\d+", official)
    if bad_career:
        if official and not bad_official:
            company["careersUrl"] = official
            company["linkType"] = "official_home"
            company["status"] = "linked"
            fixed += 1
        else:
            company["careersUrl"] = ""
            company["linkType"] = "unverified"
            company["status"] = "candidate"
            cleared += 1
    if bad_official:
        company["officialUrl"] = ""
    if not company.get("careersUrl") and company.get("officialUrl"):
        company["careersUrl"] = company["officialUrl"]
        company["linkType"] = "official_home"
        company["status"] = "linked"

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("fixed", fixed, "cleared", cleared, "union", sum(1 for c in companies if c.get("careersUrl") or c.get("officialUrl")), "missing", sum(1 for c in companies if not (c.get("careersUrl") or c.get("officialUrl"))))
