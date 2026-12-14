import json
import re
from pathlib import Path
from urllib.parse import urlparse

import requests

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
rx = re.compile(r"(career|job|zhaopin|talent|campus|recruit|apply|zhiye|mokahr|hotjob|feishu|iguopin|join|hr\.)", re.I)
bad = [x for x in companies if re.match(r"^https?://[^/]+/?$", x.get("careersUrl") or "") and not rx.search(x["careersUrl"])]

custom = {
    "特斯拉": "https://www.tesla.com/careers",
    "麦肯锡": "https://www.mckinsey.com/careers",
    "中国工商银行股份有限公司": "https://job.icbc.com.cn/",
    "中国邮政集团有限公司": "https://job.chinapost.com.cn/",
    "北京快手科技有限公司": "https://zhaopin.kuaishou.com/",
    "深圳前海微众银行股份有限公司": "https://hr.webank.com/",
    "完美世界控股集团有限公司": "https://www.wanmei.com/join/",
    "良品铺子股份有限公司": "https://www.517lppz.com/join/",
    "通富微电子股份有限公司": "https://www.tfme.com/join/",
    "郑州宇通客车股份有限公司": "https://www.yutong.com/join/",
}
session = requests.Session()
session.headers["User-Agent"] = "Mozilla/5.0"


def check(url):
    try:
        r = session.get(url, timeout=12, allow_redirects=True)
        return r.status_code, r.url
    except Exception as exc:
        return 0, str(exc)[:80]


for company in bad:
    name = company["name"]
    host = urlparse(company["careersUrl"]).hostname or ""
    brand = host.replace("www.", "").split(".")[0]
    candidates = []
    if name in custom:
        candidates.append(custom[name])
    candidates += [f"https://{brand}.zhiye.com/", f"https://{brand}.zhiye.com/campus"]
    for url in candidates:
        status, final = check(url)
        if status and status < 400 and "zhiye.com" in final:
            print("FOUND", name, "|", url, "|", status, "|", final)
            company["_candidate"] = url
            break
        elif status and status < 400 and name in custom:
            print("CUSTOM", name, "|", url, "|", status, "|", final)
            company["_candidate"] = url
            break
    if company.get("_candidate"):
        continue
    print("MISS", name, "|", brand, "|", [(u, check(u)[0]) for u in candidates])

fixed = {c["name"]: c["_candidate"] for c in bad if c.get("_candidate")}
(DATA / "direct_fix_candidates.json").write_text(json.dumps(fixed, ensure_ascii=False, indent=2), encoding="utf-8")
print("fixed", len(fixed), "of", len(bad))
