import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
con = sqlite3.connect(DATA / "raw" / "calendar.db")
con.row_factory = sqlite3.Row
entries = list(con.execute("select company, apply_url, source_url, jd_url, project_type from entry"))

BAD_HOSTS = (
    "job.zzu.edu.cn", "job.xidian.edu.cn", "career.nankai.edu.cn", "campus.niuqizp.com",
    "iguopin.com", "51job.com", "zhaopin.com", "liepin.com", "jobui.com", "maimai.cn",
    "linkedin.com", "baidu.com", "weibo.com", "gaoxiaojob.com", "yingjiesheng.com",
)
ATS = ("mokahr.com", "zhiye.com", "hotjob.cn", "feishu.cn", "mioffice.cn", "italent.cn", "beisen.com", "dayee.com")
CAREER_PATH = re.compile(r"(career|job|zhaopin|recruit|campus|talent|join|hr|xyzp|rczp|zp)", re.I)
STATE = re.compile(
    r"中国|国家|中核|中石油|中石化|中海油|国家电网|南方电网|中国移动|中国联通|中国电信|"
    r"中国建筑|中国中铁|中国铁建|中国交建|中国电建|中国能建|中国中车|中国航|中国船舶|"
    r"中国兵器|中国航天|中国电子|中国银行|中国工商|中国建设银行|中国农业银行|中国邮政|"
    r"中国人寿|中国太保|国家能源|中国华能|中国大唐|中国华电|国家电投|中国五矿|中国中化|"
    r"中国旅游|中国商飞|中国节能|中国建材|中国医药|中国远洋|中国海运|中国航空"
)


def host(url):
    try:
        return (urlparse(url).hostname or "").lower()
    except Exception:
        return ""


def direct(url):
    if not url or not url.startswith(("http://", "https://")):
        return False
    h = host(url)
    if any(bad in h for bad in BAD_HOSTS):
        return False
    if any(ats in h for ats in ATS):
        return True
    return bool(CAREER_PATH.search(urlparse(url).path or ""))


def count_by_company():
    return Counter(row["company"] for row in entries)


counts = count_by_company()
low = [
    c for c in companies
    if (c.get("sourceLists") or [""])[0] == "job_radar"
    and 3 <= counts.get(c["name"], 0) <= 4
]
low_names = {c["name"] for c in low}

aliases = {c["name"] for c in companies} | {c.get("shortName", "") for c in companies if c.get("shortName")}
best = {}
for row in entries:
    name = (row["company"] or "").strip()
    if not name or name in aliases or name in low_names:
        continue
    if STATE.search(name):
        continue
    url = row["apply_url"] or row["source_url"] or row["jd_url"] or ""
    if not direct(url):
        continue
    item = best.setdefault(name, {"name": name, "url": url, "sourceUrl": row["source_url"] or "", "types": set()})
    item["types"].add(row["project_type"] or "")

candidates = [
    item for item in best.values()
    if counts.get(item["name"], 0) >= 5
]
candidates.sort(key=lambda item: -counts.get(item["name"], 0))
selected = candidates[:len(low)]

companies = [c for c in companies if c["name"] not in low_names]
for item in selected:
    companies.append({
        "id": "",
        "name": item["name"],
        "shortName": item["name"],
        "ownership": "private",
        "ownershipDetail": "私企",
        "industry": "other",
        "sourceLists": ["job_radar"],
        "sourceUrl": item["sourceUrl"],
        "officialUrl": "",
        "careersUrl": item["url"],
        "linkType": "careers",
        "intern": any("实习" in t for t in item["types"]),
        "autumn": any(("校招" in t or "秋招" in t) for t in item["types"]),
        "status": "linked",
        "lastVerifiedAt": None,
        "importSource": "job_radar",
        "sourceRank": None,
    })
for index, company in enumerate(companies, start=1):
    company["id"] = f"c{index:03d}"
    company["order"] = index

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("removed", len(low), "selected", len(selected), "total", len(companies))
print("job_radar", sum(1 for c in companies if (c.get("sourceLists") or [""])[0] == "job_radar"))
print("new counts", [(x["name"], counts.get(x["name"], 0)) for x in selected[:20]])
