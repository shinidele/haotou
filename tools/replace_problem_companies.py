import json
from collections import Counter
from datetime import date
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
pool = json.loads((DATA / "raw" / "pool_v2_matched.json").read_text(encoding="utf-8"))
sources = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
source_url = {item["id"]: item["url"] for item in sources["nationalLists"]}

drop = {
    "重庆新鸥鹏企业(集团)有限公司",
    "河北鑫海控股集团有限公司",
    "山东创新金属科技有限公司",
    "中国卫星网络集团有限公司",
}
add = [
    ("浙江中南建设集团有限公司", "construction", "careers"),
    ("龙佰集团股份有限公司", "manufacturing", "careers"),
    ("国轩高科股份有限公司", "manufacturing", "careers"),
    ("中国光大集团股份公司", "finance", "official_home"),
]

companies = [c for c in companies if c["name"] not in drop]
pool_by_name = {c["name"]: c for c in pool}
next_id = max(int(c["id"][1:]) for c in companies) + 1

for offset, (name, industry, link_type) in enumerate(add):
    source = pool_by_name[name]
    source_id = source["sourceLists"][0] if source.get("sourceLists") else ""
    companies.append({
        "id": f"c{next_id + offset:03d}",
        "name": source["name"],
        "shortName": source.get("brandKey") or source["name"],
        "ownership": source["ownership"],
        "ownershipDetail": {"state": "央国企", "private": "私企", "foreign": "外企"}[source["ownership"]],
        "industry": industry,
        "sourceLists": source.get("sourceLists", []),
        "sourceUrl": source_url.get(source_id, ""),
        "officialUrl": source.get("officialUrl", ""),
        "careersUrl": source["careersUrl"],
        "linkType": link_type,
        "intern": source.get("intern"),
        "autumn": source.get("autumn"),
        "status": "linked",
        "lastVerifiedAt": date.today().isoformat(),
        "importSource": "replacement",
        "sourceRank": None,
    })

for index, company in enumerate(companies, start=1):
    company["order"] = index

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("total", len(companies))
print("ownership", dict(Counter(c["ownership"] for c in companies)))
print("industry", dict(Counter(c["industry"] for c in companies)))
