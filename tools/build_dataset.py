import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl

RAW = Path("data/raw")
OUT = Path("data")
OUT.mkdir(exist_ok=True)


def clean_name(name):
    name = re.sub(r"\s+", "", str(name or ""))
    name = name.replace("[", "（").replace("]", "）")
    return name.strip("，,。;；")


def normalize(name):
    name = clean_name(name)
    name = re.sub(r"（[^）]*）", "", name)
    name = name.replace("中国", "", 1) if name.startswith("中国") else name
    for suffix in ["股份有限公司", "有限责任公司", "有限公司", "集团有限公司", "集团", "公司"]:
        if name.endswith(suffix):
            name = name[: -len(suffix)]
            break
    return name


rows = []


def add(name, source, ownership, industry=None, url=None):
    name = clean_name(name)
    if not name or len(name) < 2:
        return
    rows.append({
        "name": name,
        "normalized": normalize(name),
        "sourceLists": [source],
        "ownership": ownership,
        "industry": industry,
        "officialUrl": url or "",
    })


# SASAC
sasac = json.loads((RAW / "sasac_central_soes.json").read_text(encoding="utf-8"))
by_rank = {item["rank"]: item for item in sasac}
by_rank[51] = {"rank": 51, "name": "中国南水北调集团有限公司", "officialUrl": "http://www.csnwd.com.cn/"}
for rank in range(1, 102):
    item = by_rank.get(rank)
    if item:
        add(item["name"], "sasac_central_soe", "state", "defense", item["officialUrl"])

# NDRC
text = (RAW / "ndrc_industry_education.txt").read_text(encoding="utf-8")
for line in text.splitlines():
    match = re.match(r"^\s*(\d{1,2})\s+(.+)$", line)
    if not match:
        continue
    parts = match.group(2).split()
    if len(parts) >= 2:
        add(parts[-1], "ndrc_industry_education", "state", None)

# Supply chain: first batch Excel + third batch table
wb = openpyxl.load_workbook(RAW / "supply_first_1.xlsx", read_only=True)
ws = wb["示范企业"]
for row in ws.iter_rows(min_row=4, values_only=True):
    if row and row[1]:
        add(row[1], "mofcom_supply_chain", "state", "logistics")
supply = json.loads((RAW / "mofcom_supply_rows.json").read_text(encoding="utf-8"))
for row in supply:
    if row["batch"] == "third" and len(row["cells"]) >= 2:
        add(row["cells"][1], "mofcom_supply_chain", "state", "logistics")

# Culture bases
culture_text = (RAW / "culture_bases.txt").read_text(encoding="utf-8")
for line in culture_text.splitlines():
    line = clean_name(line)
    if len(line) < 5 or line.isdigit():
        continue
    if line.startswith("附件") or "名单" in line or line.startswith("（") or line.startswith("("):
        continue
    if re.search(r"(公司|集团|基地|中心|厂|店|园|社|院|馆|城|工坊|合作社)$", line):
        add(line, "mofcom_culture_base", "private", "culture")

# Foreign supplement
foreign = [
    "宝洁", "联合利华", "欧莱雅", "玛氏", "雀巢", "可口可乐", "百事", "耐克", "阿迪达斯",
    "星巴克", "麦当劳", "肯德基", "特斯拉", "大众汽车", "宝马", "奔驰", "丰田", "本田",
    "日产", "通用汽车", "福特", "博世", "西门子", "施耐德电气", "ABB", "飞利浦",
    "通用电气", "霍尼韦尔", "3M", "英特尔", "微软", "苹果", "亚马逊", "IBM", "甲骨文",
    "SAP", "思科", "戴尔", "惠普", "三星", "LG", "索尼", "松下", "佳能", "尼康",
    "富士胶片", "三菱", "日立", "东芝", "花王", "资生堂", "尤妮佳", "强生", "辉瑞",
    "默克", "罗氏", "诺华", "阿斯利康", "葛兰素史克", "赛诺菲", "拜耳", "礼来",
    "诺和诺德", "麦肯锡", "波士顿咨询", "贝恩", "埃森哲", "德勤", "普华永道",
    "安永", "毕马威", "奥美", "WPP", "阳狮", "电通", "宜家",
]
for name in foreign:
    add(name, "foreign_supplement", "foreign", None)

# Dedupe
merged = {}
for row in rows:
    key = row["normalized"]
    if not key:
        continue
    if key in merged:
        for source in row["sourceLists"]:
            if source not in merged[key]["sourceLists"]:
                merged[key]["sourceLists"].append(source)
        if not merged[key]["officialUrl"] and row["officialUrl"]:
            merged[key]["officialUrl"] = row["officialUrl"]
        if merged[key]["ownership"] == "private" and row["ownership"] == "state":
            merged[key]["ownership"] = "state"
    else:
        merged[key] = row

candidates = list(merged.values())

# Match job_radar targets/entries for official links and recruitment flags
targets = json.loads((RAW / "job_radar_targets.json").read_text(encoding="utf-8"))
entries = json.loads((RAW / "job_radar_entries.json").read_text(encoding="utf-8"))
entries_by_group = defaultdict(list)
for entry in entries:
    entries_by_group[entry["group_name"]].append(entry)

target_index = defaultdict(list)
for target in targets:
    target_index[normalize(target["name"])].append(target["name"])

for company in candidates:
    key = company["normalized"]
    matches = target_index.get(key, [])
    if not matches:
        # try substring match on normalized target names
        for target_key, names in target_index.items():
            if key and (key in target_key or target_key in key) and min(len(key), len(target_key)) >= 3:
                matches.extend(names)
                break
    company["_radarMatches"] = matches[:3]

Path("data/raw/candidates_merged.json").write_text(
    json.dumps(candidates, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("candidates", len(candidates))
print("ownership", Counter(c["ownership"] for c in candidates))
print("sources", Counter(s for c in candidates for s in c["sourceLists"]))
print("with official url", sum(1 for c in candidates if c["officialUrl"]))
print("with radar match", sum(1 for c in candidates if c["_radarMatches"]))
print("foreign", [c["name"] for c in candidates if c["ownership"] == "foreign"][:20])
