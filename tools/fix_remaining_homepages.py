import json
import re
from collections import Counter
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
radar = json.loads((DATA / "radar_129.json").read_text(encoding="utf-8"))
rx = re.compile(r"(career|job|zhaopin|talent|campus|recruit|apply|zhiye|mokahr|hotjob|feishu|iguopin|join|hr\.)", re.I)

direct_map = {
    "中国兵器装备集团有限公司": "https://www.csgc.com.cn/csgc/rlzy/rczp/A003006005Gone1.html",
    "中国中化控股有限责任公司": "https://sinochem.hotjob.cn/",
    "中国五矿集团有限公司": "https://www.minmetals.com.cn/jrwm/",
    "中国商用飞机有限责任公司": "http://zhaopin.comac.cc/",
    "国家电力投资集团有限公司": "https://www.spic.com.cn/2021/jrwm/",
    "中国铁路工程集团有限公司": "https://www.crec.cn/web/rlzy65/rczp11/index.html",
    "中国电气装备集团有限公司": "https://www.cee-group.cn/xxgk/jrwm.htm",
    "中国民生银行股份有限公司": "http://career.cmbc.com.cn:8080/index.jsp#/app/home",
    "中国一重集团有限公司": "https://www.cfhi.com/yizhonggroup/rlzy/rczp/index.shtml",
    "中国节能环保集团有限公司": "https://www.cecep.cn/cecep/zyly/rczp/jngs/A008014003001Gone1.html",
    "良品铺子股份有限公司": "http://lppz.zhiye.com/",
    "北京快手科技有限公司": "https://zhaopin.kuaishou.cn/",
    "深圳前海微众银行股份有限公司": "https://hr.webank.com/",
    "郑州宇通客车股份有限公司": "https://www.yutong.com/join/",
    "特斯拉": "https://www.tesla.com/careers",
    "麦肯锡": "https://www.mckinsey.com/careers",
    "中国工商银行股份有限公司": "https://job.icbc.com.cn/",
    "中国邮政集团有限公司": "https://job.chinapost.com.cn/",
}

bad = [x for x in companies if re.match(r"^https?://[^/]+/?$", x.get("careersUrl") or "") and not rx.search(x["careersUrl"])]
bad_names = {x["name"] for x in bad}

kept = []
removed = []
for company in bad:
    if company["name"] in direct_map:
        company["careersUrl"] = direct_map[company["name"]]
        company["linkType"] = "careers"
        company["status"] = "linked"
        company["importSource"] = "manual_homepage_fix"
        kept.append(company["name"])
    else:
        removed.append(company["name"])

companies = [c for c in companies if c["name"] not in set(removed)]
need = len(removed)
existing = {c["name"] for c in companies}
added = 0
for source in radar:
    if source["name"] in existing:
        continue
    companies.append({
        "id": "",
        "name": source["name"],
        "shortName": source.get("shortName") or source["name"],
        "ownership": "private",
        "ownershipDetail": "私企",
        "industry": source.get("industry") or "other",
        "sourceLists": ["job_radar"],
        "sourceUrl": source.get("sourceUrl", ""),
        "officialUrl": source.get("officialUrl", ""),
        "careersUrl": source["careersUrl"],
        "linkType": "careers",
        "intern": source.get("intern"),
        "autumn": source.get("autumn"),
        "status": "linked",
        "lastVerifiedAt": None,
        "importSource": "job_radar",
        "sourceRank": None,
    })
    readded = source["name"]
    existing.add(readded)
    added += 1
    if added >= need:
        break

companies = companies[:500]
for index, company in enumerate(companies, start=1):
    company["id"] = f"c{index:03d}"
    company["order"] = index
DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("bad", len(bad), "direct_kept", len(kept), "replaced", len(removed), "added", added)
print("total", len(companies), "ownership", Counter(c["ownership"] for c in companies))
print("linkType", Counter(c["linkType"] for c in companies), "status", Counter(c["status"] for c in companies))
print("sources", Counter((c.get("sourceLists") or ["?"])[0] for c in companies))
print("removed", removed)
