import json
import re
import sqlite3
from pathlib import Path
from urllib.parse import urlparse

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
expansion = json.loads((DATA / "expansion_candidates.json").read_text(encoding="utf-8"))
have = {c["name"] for c in companies}
aliases = have | {c.get("shortName", "") for c in companies if c.get("shortName")}
alt_names = {c["name"] for c in expansion}
con = sqlite3.connect(DATA / "raw" / "calendar.db")
con.row_factory = sqlite3.Row
rows = list(con.execute("select company, apply_url, source_url, jd_url, source_name, project_type from entry"))

BAD_HOSTS = (
    "job.zzu.edu.cn", "job.xidian.edu.cn", "career.nankai.edu.cn", "campus.niuqizp.com",
    "iguopin.com", "51job.com", "zhaopin.com", "liepin.com", "jobui.com", "boss直聘",
    "maimai.cn", "linkedin.com", "baidu.com", "weibo.com", "gaoxiaojob.com", "yingjiesheng.com",
)
STATE = re.compile(
    r"中国|国家|中核|中石油|中石化|中海油|国家电网|南方电网|中国移动|中国联通|中国电信|"
    r"中国建筑|中国中铁|中国铁建|中国交建|中国电建|中国能建|中国中车|中国航|中国船舶|"
    r"中国兵器|中国航天|中国电子|中国银行|中国工商|中国建设银行|中国农业银行|中国邮政|"
    r"中国人寿|中国太保|国家能源|中国华能|中国大唐|中国华电|国家电投|中国五矿|中国中化|"
    r"中国旅游|中国商飞|中国节能|中国建材|中国医药|中国远洋|中国海运|中国航空"
)
ATS = ("mokahr.com", "zhiye.com", "hotjob.cn", "feishu.cn", "mioffice.cn", "italent.cn", "beisen.com", "dayee.com")
CAREER_PATH = re.compile(r"(career|job|zhaopin|recruit|campus|talent|join|hr|xyzp|rczp|zp)", re.I)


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
    if CAREER_PATH.search(urlparse(url).path or ""):
        return True
    return False


best = {}
for row in rows:
    name = (row["company"] or "").strip()
    url = row["apply_url"] or row["source_url"] or row["jd_url"] or ""
    if not name or name in have or name in alt_names:
        continue
    if name in aliases or not re.search(r"[\u4e00-\u9fff]", name):
        continue
    if any(len(name) >= 2 and (name in full or full in name) for full in aliases):
        continue
    if STATE.search(name):
        continue
    if not direct(url):
        continue
    if name not in best:
        best[name] = {
            "name": name,
            "shortName": "",
            "ownership": "private",
            "ownershipDetail": "私企",
            "industry": "other",
            "sourceLists": ["job_radar"],
            "sourceUrl": row["source_url"] or "",
            "careersUrl": url,
            "linkType": "careers",
            "intern": "实习" in (row["project_type"] or ""),
            "autumn": "校招" in (row["project_type"] or "") or "秋招" in (row["project_type"] or ""),
            "status": "linked",
            "importSource": "job_radar",
        }

selected = list(best.values())[:140]
(DATA / "radar_129.json").write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8")
print("unique private-like direct candidates", len(best), "selected", len(selected))
for item in selected[:20]:
    print(item["name"], "|", item["careersUrl"])
