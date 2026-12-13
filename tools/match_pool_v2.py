import json
import re
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path("data")
RAW = DATA / "raw"

CITY_PREFIXES = [
    "北京", "上海", "天津", "重庆", "河北", "山西", "辽宁", "吉林", "黑龙江", "江苏",
    "浙江", "安徽", "福建", "江西", "山东", "河南", "湖北", "湖南", "广东", "广西",
    "海南", "四川", "贵州", "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆",
    "内蒙古", "香港", "澳门", "台湾",
]
LEGAL_SUFFIXES = [
    "股份有限公司", "有限责任公司", "有限公司", "集团有限公司", "集团", "公司",
]
GENERIC_TOKENS = [
    "网络科技", "数据科技", "文化科技", "信息科技", "智能科技", "科技", "文化",
    "传媒", "发展", "投资", "控股", "股份", "集团", "公司", "有限", "责任",
    "产业", "实业",
]


def brand_key(name):
    name = re.sub(r"\s+", "", str(name or ""))
    name = re.sub(r"[（(][^）)]*[）)]", "", name)
    for prefix in CITY_PREFIXES:
        if name.startswith(prefix) and len(name) > len(prefix) + 2:
            name = name[len(prefix):]
            break
    if name.startswith("中国") and len(name) > 2:
        name = name[2:]
    for suffix in LEGAL_SUFFIXES:
        if name.endswith(suffix):
            name = name[: -len(suffix)]
            break
    for token in GENERIC_TOKENS:
        if name.endswith(token) and len(name) - len(token) >= 2:
            name = name[: -len(token)]
            break
    return name

pool = json.loads((RAW / "pool_v2.json").read_text(encoding="utf-8"))
targets = json.loads((RAW / "job_radar_targets.json").read_text(encoding="utf-8"))
entries = json.loads((RAW / "job_radar_entries.json").read_text(encoding="utf-8"))

entries_by_group = defaultdict(list)
for entry in entries:
    entries_by_group[entry["group_name"]].append(entry)
    if entry.get("company"):
        entries_by_group[entry["company"]].append(entry)

# exact brandKey index from targets and all entry group/company names
target_index = defaultdict(set)
for target in targets:
    target_index[target["name"]].add(target["name"])
    target_index[brand_key(target["name"])].add(target["name"])
    for alias in json.loads(target.get("data_companies") or "[]"):
        target_index[alias].add(target["name"])
        target_index[brand_key(alias)].add(target["name"])
for entry in entries:
    for name in [entry.get("group_name"), entry.get("company")]:
        if name:
            target_index[name].add(name)
            target_index[brand_key(name)].add(name)

ALIASES = {
    "中国核工业集团有限公司": "中核集团",
    "中国航天科技集团有限公司": "航天科技",
    "中国航天科工集团有限公司": "航天科工",
    "中国航空工业集团有限公司": "航空工业",
    "中国船舶集团有限公司": "中国船舶",
    "中国兵器工业集团有限公司": "中国兵器工业",
    "中国兵器装备集团有限公司": "中国兵器装备",
    "中国电子科技集团有限公司": "中国电科",
    "中国石油天然气集团有限公司": "中国石油",
    "中国石油化工集团有限公司": "中国石化",
    "中国海洋石油集团有限公司": "中国海油",
    "国家电网有限公司": "国家电网",
    "中国南方电网有限责任公司": "南方电网",
    "中国华能集团有限公司": "中国华能",
    "中国大唐集团有限公司": "中国大唐",
    "中国华电集团有限公司": "中国华电",
    "国家电力投资集团有限公司": "国家电投",
    "中国长江三峡集团有限公司": "三峡集团",
    "国家能源投资集团有限责任公司": "国家能源集团",
    "中国电信集团有限公司": "中国电信",
    "中国联合网络通信集团有限公司": "中国联通",
    "中国移动通信集团有限公司": "中国移动",
    "中国电子信息产业集团有限公司": "中国电子",
    "中国第一汽车集团有限公司": "中国一汽",
    "东风汽车集团有限公司": "东风汽车",
    "中国一重集团有限公司": "中国一重",
    "中国机械工业集团有限公司": "国机集团",
    "鞍钢集团有限公司": "鞍钢集团",
    "中国宝武钢铁集团有限公司": "中国宝武",
    "中国铝业集团有限公司": "中国铝业",
    "中国远洋海运集团有限公司": "中远海运",
    "中国航空集团有限公司": "中国国航",
    "中国东方航空集团有限公司": "东方航空",
    "中国南方航空集团有限公司": "南方航空",
    "中国中化控股有限责任公司": "中化集团",
    "中粮集团有限公司": "中粮",
    "中国五矿集团有限公司": "中国五矿",
    "中国通用技术（集团）控股有限责任公司": "通用技术集团",
    "中国建筑集团有限公司": "中国建筑",
    "中国储备粮管理集团有限公司": "中储粮",
    "招商局集团有限公司": "招商局",
    "华润（集团）有限公司": "华润",
    "中国商用飞机有限责任公司": "中国商飞",
    "中国节能环保集团有限公司": "中国节能",
    "中国诚通控股集团有限公司": "中国诚通",
    "中国中煤能源集团有限公司": "中国中煤",
    "中国煤炭科工集团有限公司": "中煤科工",
    "中国化学工程集团有限公司": "中国化学",
    "中国建材集团有限公司": "中国建材",
    "中国有色矿业集团有限公司": "中国有色",
    "中国稀土集团有限公司": "中国稀土",
    "中国中车集团有限公司": "中国中车",
    "中国铁路工程集团有限公司": "中国中铁",
    "中国铁道建筑集团有限公司": "中国铁建",
    "中国交通建设集团有限公司": "中国交建",
    "中国医药集团有限公司": "国药集团",
    "中国保利集团有限公司": "保利",
    "中国煤炭地质总局": "中国煤炭地质总局",
    "中国民航信息集团有限公司": "中国航信",
    "中国航空器材集团有限公司": "中国航空器材",
    "中国电力建设集团有限公司": "中国电建",
    "中国能源建设集团有限公司": "中国能建",
    "中国安能建设集团有限公司": "中国安能",
    "中国黄金集团有限公司": "中国黄金",
    "中国广核集团有限公司": "中广核",
    "华侨城集团有限公司": "华侨城",
    "中国电气装备集团有限公司": "中国电气装备",
    "中国物流集团有限公司": "中国物流",
}
CAMPUS = {"校招", "秋招", "秋招正式批", "秋招补录", "提前批", "春招"}
INTERN = {"实习", "日常实习", "暑期实习", "寒假实习"}

results = []
for company in pool:
    names = set(target_index.get(company["name"], set()))
    names.update(target_index.get(company["brandKey"], set()))
    alias = ALIASES.get(company["name"])
    if alias:
        names.add(alias)
    related = []
    for name in names:
        related.extend(entries_by_group.get(name, []))
    campus = [e for e in related if e["project_type"] in CAMPUS and e["apply_url"]]
    intern = [e for e in related if e["project_type"] in INTERN and e["apply_url"]]
    chosen = (campus or intern or [e for e in related if e["apply_url"]] or [None])[0]
    item = dict(company)
    item["careersUrl"] = chosen["apply_url"] if chosen else ""
    item["linkType"] = "careers" if chosen else ""
    item["intern"] = bool(intern)
    item["autumn"] = bool(campus)
    item["jobRadarMatches"] = sorted(names)
    item["jobRadarTypes"] = sorted({e["project_type"] for e in related})
    results.append(item)

Path(RAW / "pool_v2_matched.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print("pool", len(results), "with url", sum(1 for r in results if r["careersUrl"]))
for ownership in ["state", "private", "foreign"]:
    rows = [r for r in results if r["ownership"] == ownership]
    print(ownership, len(rows), "url", sum(1 for r in rows if r["careersUrl"]))
print("autumn", sum(1 for r in results if r["autumn"]), "intern", sum(1 for r in results if r["intern"]))
print("unmatched sample", [r["name"] for r in results if not r["careersUrl"]][:30])
