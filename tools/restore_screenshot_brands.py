import json
from collections import Counter
from datetime import date
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))

restore = [
    {
        "name": "小米通讯技术有限公司",
        "shortName": "小米通讯技术",
        "ownership": "private",
        "ownershipDetail": "私企",
        "industry": "internet",
        "sourceLists": ["private_top500"],
        "sourceUrl": "https://www.ahchanye.com/cyxt/58214.html",
        "officialUrl": "https://www.mi.com/",
        "careersUrl": "https://hr.xiaomi.com/",
        "linkType": "careers",
        "intern": False,
        "autumn": False,
        "status": "linked",
        "lastVerifiedAt": None,
        "importSource": "manual_restore",
        "sourceRank": None,
    },
    {
        "name": "蚂蚁科技集团股份有限公司",
        "shortName": "蚂蚁科技",
        "ownership": "private",
        "ownershipDetail": "私企",
        "industry": "internet",
        "sourceLists": ["private_top500"],
        "sourceUrl": "https://www.ahchanye.com/cyxt/58214.html",
        "officialUrl": "https://www.antgroup.com/",
        "careersUrl": "https://talent.antgroup.com/",
        "linkType": "careers",
        "intern": False,
        "autumn": False,
        "status": "linked",
        "lastVerifiedAt": None,
        "importSource": "manual_restore",
        "sourceRank": None,
    },
    {
        "name": "万达控股集团有限公司",
        "shortName": "万达控股",
        "ownership": "private",
        "ownershipDetail": "私企",
        "industry": "construction",
        "sourceLists": ["private_top500"],
        "sourceUrl": "https://www.ahchanye.com/cyxt/58214.html",
        "officialUrl": "https://www.wanda.cn/",
        "careersUrl": "https://wanda.hotjob.cn/",
        "linkType": "careers",
        "intern": False,
        "autumn": False,
        "status": "linked",
        "lastVerifiedAt": None,
        "importSource": "manual_restore",
        "sourceRank": None,
    },
]

existing = {c["name"] for c in companies}
add = [c for c in restore if c["name"] not in existing]
remove = [c["name"] for c in companies if (c.get("sourceLists") or [""])[0] == "job_radar"][-len(add):]
companies = [c for c in companies if c["name"] not in set(remove)]
companies.extend(add)
companies = companies[:500]
for index, company in enumerate(companies, start=1):
    company["id"] = f"c{index:03d}"
    company["order"] = index

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("added", [c["name"] for c in add], "removed", remove, "total", len(companies))
print("ownership", Counter(c["ownership"] for c in companies))
print("sources", Counter((c.get("sourceLists") or ["?"])[0] for c in companies))
