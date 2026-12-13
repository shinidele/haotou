import json
import re
from collections import defaultdict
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
    "产业", "实业", "控股集团", "发展集团",
]
CAMPUS = {"校招", "秋招", "秋招正式批", "秋招补录", "提前批", "春招"}
INTERN = {"实习", "日常实习", "暑期实习", "寒假实习"}


def clean(name):
    return re.sub(r"\s+", "", str(name or "")).strip("，,。;；")


def brand_key(name):
    name = clean(name)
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


candidates = json.loads((DATA / "candidates.json").read_text(encoding="utf-8"))
targets = json.loads((RAW / "job_radar_targets.json").read_text(encoding="utf-8"))
entries = json.loads((RAW / "job_radar_entries.json").read_text(encoding="utf-8"))

entries_by_group = defaultdict(list)
for entry in entries:
    entries_by_group[entry["group_name"]].append(entry)

target_index = defaultdict(set)
for target in targets:
    key = brand_key(target["name"])
    if key:
        target_index[key].add(target["name"])
    for alias in json.loads(target.get("data_companies") or "[]"):
        alias_key = brand_key(alias)
        if alias_key:
            target_index[alias_key].add(target["name"])

results = []
for company in candidates:
    key = brand_key(company["name"])
    matches = set(target_index.get(key, set()))
    if not matches:
        for target_key, names in target_index.items():
            if key and target_key and len(key) >= 2 and len(target_key) >= 2 and (key in target_key or target_key in key):
                matches.update(names)
                if len(matches) > 4:
                    break
    related = []
    for name in matches:
        related.extend(entries_by_group.get(name, []))
    campus = [e for e in related if e["project_type"] in CAMPUS and e["apply_url"]]
    intern = [e for e in related if e["project_type"] in INTERN and e["apply_url"]]
    chosen = (campus or intern or [e for e in related if e["apply_url"]] or [None])[0]
    results.append({
        "id": company["id"],
        "name": company["name"],
        "brandKey": key,
        "matches": sorted(matches),
        "careersUrl": chosen["apply_url"] if chosen else "",
        "linkType": "careers" if chosen else "",
        "intern": bool(intern),
        "autumn": bool(campus),
        "projectTypes": sorted({e["project_type"] for e in related}),
    })

Path(RAW / "radar_matches.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print("candidates", len(results))
print("with career url", sum(1 for r in results if r["careersUrl"]))
print("with autumn", sum(1 for r in results if r["autumn"]))
print("with intern", sum(1 for r in results if r["intern"]))
print("unmatched sample", [r["name"] for r in results if not r["matches"]][:30])
