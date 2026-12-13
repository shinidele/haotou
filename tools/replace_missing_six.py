import json
from collections import Counter
from datetime import date
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
pool = json.loads((DATA / "raw" / "pool_v2_matched.json").read_text(encoding="utf-8"))
sources = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
source_url = {item["id"]: item["url"] for item in sources["nationalLists"]}

drop_names = {
    "中国特种化工集团有限公司",
    "中国雅江集团有限公司",
    "上海归藏投资管理有限公司",
    "日善电脑配件(嘉善)有限公司",
    "江苏新霖飞投资有限公司",
    "河北新武安钢铁集团烘熔钢铁有限公司",
}
add_names = [
    "中国工商银行股份有限公司",
    "中国建设银行股份有限公司",
    "中国邮政集团有限公司",
    "上海喜马拉雅科技有限公司",
    "赛轮集团股份有限公司",
    "厦门国贸集团股份有限公司",
]

companies = [c for c in companies if c["name"] not in drop_names]
pool_by_name = {c["name"]: c for c in pool}
next_id = max(int(c["id"][1:]) for c in companies) + 1
for offset, name in enumerate(add_names):
    source = pool_by_name[name]
    companies.append({
        "id": f"c{next_id + offset:03d}",
        "name": source["name"],
        "shortName": source.get("shortName") or source.get("brandKey") or name,
        "ownership": source["ownership"],
        "ownershipDetail": {"state": "央国企", "private": "私企", "foreign": "外企"}[source["ownership"]],
        "industry": source.get("industry") or "other",
        "sourceLists": source.get("sourceLists", []),
        "sourceUrl": source_url.get((source.get("sourceLists") or [""])[0], ""),
        "officialUrl": source.get("officialUrl", ""),
        "careersUrl": source["careersUrl"],
        "linkType": "careers",
        "intern": source.get("intern"),
        "autumn": source.get("autumn"),
        "status": "linked",
        "lastVerifiedAt": date.today().isoformat(),
        "importSource": "alternate",
        "sourceRank": None
    })

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("total", len(companies), "missing", sum(1 for c in companies if not (c.get("careersUrl") or c.get("officialUrl"))))
print(Counter(c["ownership"] for c in companies))
