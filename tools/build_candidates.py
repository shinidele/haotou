import json
import re
from pathlib import Path

RAW = Path("data/raw")


def clean_name(name):
    name = re.sub(r"\s+", "", name)
    name = name.replace("[", "（").replace("]", "）")
    return name.strip("，,。;；")


def normalize(name):
    name = clean_name(name)
    name = re.sub(r"（[^）]*）", "", name)
    for suffix in ["股份有限公司", "有限责任公司", "有限公司", "集团有限公司", "集团", "公司"]:
        if name.endswith(suffix):
            name = name[: -len(suffix)]
            break
    return name


def add(rows, name, source, ownership, industry=None, url=None):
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


rows = []

# 1. SASAC 101
sasac = json.loads((RAW / "sasac_central_soes.json").read_text(encoding="utf-8"))
by_rank = {item["rank"]: item for item in sasac}
by_rank[51] = {"rank": 51, "name": "中国南水北调集团有限公司", "officialUrl": "http://www.csnwd.com.cn/"}
for rank in range(1, 102):
    item = by_rank.get(rank)
    if item:
        add(rows, item["name"], "sasac_central_soe", "state", None, item["officialUrl"])

# 2. NDRC 63
text = (RAW / "ndrc_industry_education.txt").read_text(encoding="utf-8")
for line in text.splitlines():
    match = re.match(r"^\s*(\d{1,2})\s+(.+)$", line)
    if not match:
        continue
    parts = match.group(2).split()
    if len(parts) < 2:
        continue
    add(rows, parts[-1], "ndrc_industry_education", "state", None)

# 3. Supply chain third batch (46)
supply = json.loads((RAW / "mofcom_supply_rows.json").read_text(encoding="utf-8"))
for row in supply:
    if row["batch"] != "third" or len(row["cells"]) < 2:
        continue
    add(rows, row["cells"][1], "mofcom_supply_chain", "state", "物流/供应链")

# 4. Cultural bases (384)
culture_text = (RAW / "culture_bases.txt").read_text(encoding="utf-8")
culture_count = 0
for line in culture_text.splitlines():
    line = clean_name(line)
    if len(line) < 5 or line.isdigit():
        continue
    if line.startswith("附件") or "名单" in line or line.startswith("（") or line.startswith("("):
        continue
    if re.search(r"(公司|集团|基地|中心|厂|店|园|社|院|馆|城|工坊|合作社)$", line):
        add(rows, line, "mofcom_culture_base", "private", "文化/传媒/娱乐")
        culture_count += 1

# 5. Foreign supplement: job_radar foreign + curated
foreign = [
    ("宝洁", "procter_gamble"), ("联合利华", "unilever"), ("欧莱雅", "loreal"), ("玛氏", "mars"),
    ("雀巢", "nestle"), ("可口可乐", "coca_cola"), ("百事", "pepsi"), ("耐克", "nike"),
    ("阿迪达斯", "adidas"), ("星巴克", "starbucks"), ("麦当劳", "mcdonalds"), ("肯德基", "kfc"),
    ("特斯拉", "tesla"), ("大众汽车", "volkswagen"), ("宝马", "bmw"), ("奔驰", "mercedes_benz"),
    ("丰田", "toyota"), ("本田", "honda"), ("日产", "nissan"), ("通用汽车", "gm"),
    ("福特", "ford"), ("博世", "bosch"), ("西门子", "siemens"), ("施耐德电气", "schneider"),
    ("ABB", "abb"), ("飞利浦", "philips"), ("通用电气", "ge"), ("霍尼韦尔", "honeywell"),
    ("3M", "3m"), ("英特尔", "intel"), ("微软", "microsoft"), ("苹果", "apple"),
    ("亚马逊", "amazon"), ("IBM", "ibm"), ("甲骨文", "oracle"), ("SAP", "sap"),
    ("思科", "cisco"), ("戴尔", "dell"), ("惠普", "hp"), ("三星", "samsung"),
    ("LG", "lg"), ("索尼", "sony"), ("松下", "panasonic"), ("佳能", "canon"),
    ("尼康", "nikon"), ("富士胶片", "fujifilm"), ("三菱", "mitsubishi"), ("日立", "hitachi"),
    ("东芝", "toshiba"), ("花王", "kao"), ("资生堂", "shiseido"), ("尤妮佳", "unicharm"),
    ("强生", "johnson_johnson"), ("辉瑞", "pfizer"), ("默克", "merck"), ("罗氏", "roche"),
    ("诺华", "novartis"), ("阿斯利康", "astrazeneca"), ("葛兰素史克", "gsk"), ("赛诺菲", "sanofi"),
    ("拜耳", "bayer"), ("礼来", "eli_lilly"), ("诺和诺德", "novo_nordisk"), ("麦肯锡", "mckinsey"),
    ("波士顿咨询", "bcg"), ("贝恩", "bain"), ("埃森哲", "accenture"), ("德勤", "deloitte"),
    ("普华永道", "pwc"), ("安永", "ey"), ("毕马威", "kpmg"), ("奥美", "ogilvy"),
    ("WPP", "wpp"), ("阳狮", "publicis"), ("电通", "dentsu"), ("宜家", "ikea"),
]
for name, slug in foreign:
    add(rows, name, "foreign_supplement", "foreign", None)

# dedupe by normalized, merge sources
merged = {}
for row in rows:
    key = row["normalized"]
    if key in merged:
        for source in row["sourceLists"]:
            if source not in merged[key]["sourceLists"]:
                merged[key]["sourceLists"].append(source)
        if not merged[key]["officialUrl"] and row["officialUrl"]:
            merged[key]["officialUrl"] = row["officialUrl"]
    else:
        merged[key] = row

candidates = list(merged.values())
Path("data/raw/candidates.json").write_text(
    json.dumps(candidates, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("total rows", len(rows), "unique", len(candidates), "culture", culture_count)
from collections import Counter
print("sources", Counter(s for c in candidates for s in c["sourceLists"]))
print("ownership", Counter(c["ownership"] for c in candidates))
print("first", [c["name"] for c in candidates[:10]])
print("last", [c["name"] for c in candidates[-10:]])
