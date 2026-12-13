import json
import re
from collections import Counter
from pathlib import Path

DATA = Path("data")
RAW = DATA / "raw"

pool = json.loads((RAW / "pool_v2_matched.json").read_text(encoding="utf-8"))
private = json.loads((RAW / "private_top500.json").read_text(encoding="utf-8"))
sources = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
source_url = {item["id"]: item["url"] for item in sources["nationalLists"]}
source_url["foreign_supplement"] = sources["nationalLists"][-1]["url"]

rank_by_name = {item["name"]: item["rank"] for item in private}


def private_rank(row):
    if row["name"] in rank_by_name:
        return rank_by_name[row["name"]]
    for name, rank in rank_by_name.items():
        if row["brandKey"] and (row["brandKey"] in name or name in row["name"]):
            return rank
    return 9999


def industry_of(row):
    name = row["name"]
    sector = row.get("sector", "")
    rules = [
        ("defense", r"核工业|航天|航空|兵器|船舶|军工|航发|雷达|导弹"),
        ("finance", r"银行|保险|证券|基金|金融|资本|信托|期货|资产"),
        ("health", r"医药|药业|医疗|生物|健康|制药|医院|医疗器械"),
        ("auto", r"汽车|新能源车|电动车|整车|出行|轮胎"),
        ("energy", r"石油|石化|化工|能源|电力|电网|煤炭|煤业|核能|燃气|新能源|光伏|风电|储能"),
        ("electronics", r"电子|半导体|芯片|通信|光电|显示|集成电路|智能科技"),
        ("internet", r"互联网|网络|软件|信息|数据|智能|科技|电子商务|平台"),
        ("agriculture", r"农业|食品|牧|乳业|粮油|饲料|养殖|酒业|饮料"),
        ("culture", r"文化|传媒|影视|娱乐|游戏|动漫|广告|出版|演艺|旅游"),
        ("logistics", r"物流|供应链|快递|航运|港口|运输|仓储"),
        ("construction", r"建筑|建设|地产|置业|工程|基建|水泥|建材"),
        ("consulting", r"咨询|会计|律师|审计|设计院|研究院"),
        ("education", r"教育|学校|培训|酒店|旅游"),
        ("public", r"环保|环境|水务|公用|燃气|园林"),
    ]
    for industry, pattern in rules:
        if re.search(pattern, name):
            return industry
    if "文化" in sector:
        return "culture"
    if "金融" in sector or "银行" in sector:
        return "finance"
    if "医药" in sector:
        return "health"
    if "汽车" in sector:
        return "auto"
    return "other"


state = [row for row in pool if row["ownership"] == "state"]
foreign = [row for row in pool if row["ownership"] == "foreign"]
private_rows = sorted([row for row in pool if row["ownership"] == "private"], key=private_rank)

selected = state + foreign
selected.extend(private_rows[: max(0, 500 - len(selected))])
selected = selected[:500]

for index, row in enumerate(selected, start=1):
    row["id"] = f"c{index:03d}"
    row["shortName"] = row["brandKey"]
    row["ownershipDetail"] = {"state": "央国企", "private": "私企", "foreign": "外企"}[row["ownership"]]
    row["industry"] = industry_of(row)
    row["sourceUrl"] = source_url.get(row["sourceLists"][0], "")
    row["linkType"] = row.get("linkType") or "unverified"
    row["status"] = "linked" if row.get("careersUrl") else "candidate"
    row["lastVerifiedAt"] = None
    row.pop("jobRadarMatches", None)
    row.pop("jobRadarTypes", None)

DATA.joinpath("companies.json").write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8")

summary = {
    "total": len(selected),
    "byOwnership": dict(Counter(row["ownership"] for row in selected)),
    "byIndustry": dict(Counter(row["industry"] for row in selected)),
    "withCareers": sum(1 for row in selected if row.get("careersUrl")),
    "withOfficialUrl": sum(1 for row in selected if row.get("officialUrl")),
    "autumn": sum(1 for row in selected if row.get("autumn")),
    "intern": sum(1 for row in selected if row.get("intern")),
    "directRate": round(sum(1 for row in selected if row.get("linkType") == "careers") / len(selected), 4),
    "target": 500,
    "note": "500 家已选入，链接核验仍在进行；careersUrl 为空表示待补。"
}
DATA.joinpath("coverage.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
print("sample", [(r["name"], r["ownership"], r["industry"], r["linkType"]) for r in selected[:8]])
