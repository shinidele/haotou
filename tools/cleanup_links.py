import json
import re
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))

BAD_URL_PARTS = [
    "portshanghai.com.cn", "tianjin-port.com", "hemei.cn", "jiebai.com",
    "cqrb.com.cn", "gdguangdong.com", "zdic.net", "hanyuguoxue.com",
    "baike.baidu.com", "jobui.com", "gaoxiaojob.com", "liepin.com",
    "zhaopin.com", "51job.com", "zhipin.com", "nowcoder.com",
]
BAD_SOURCE = ["上海国际港务", "天津港股份有限公司", "杭州解百", "重庆路桥"]

cleared = 0
for company in companies:
    url = company.get("careersUrl") or ""
    source = company.get("sourceCompany") or ""
    if any(part in url for part in BAD_URL_PARTS) or any(part in source for part in BAD_SOURCE):
        company["careersUrl"] = ""
        company["linkType"] = "unverified"
        company["status"] = "candidate"
        company["intern"] = None
        company["autumn"] = None
        cleared += 1
    elif source and company.get("linkType") in ("careers", "official_home"):
        aliases = [company.get("shortName") or "", company["name"]]
        if not any(alias and len(alias) >= 2 and alias in source for alias in aliases):
            company["careersUrl"] = ""
            company["linkType"] = "unverified"
            company["status"] = "candidate"
            cleared += 1

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("cleared", cleared, "with links", sum(1 for c in companies if c.get("careersUrl")))
