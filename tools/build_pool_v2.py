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


rows = []


def add(name, source, ownership, industry=None, url=None):
    name = clean(name)
    key = brand_key(name)
    if len(name) < 2 or not key:
        return
    rows.append({
        "name": name,
        "brandKey": key,
        "sourceLists": [source],
        "ownership": ownership,
        "industry": industry or "other",
        "officialUrl": url or "",
    })


# 1. SASAC 101
sasac = json.loads((RAW / "sasac_central_soes.json").read_text(encoding="utf-8"))
by_rank = {item["rank"]: item for item in sasac}
by_rank[51] = {"rank": 51, "name": "中国南水北调集团有限公司", "officialUrl": "http://www.csnwd.com.cn/"}
for rank in range(1, 102):
    item = by_rank.get(rank)
    if item:
        add(item["name"], "sasac_central_soe", "state", "defense", item["officialUrl"])

# 2. NDRC 63
ndrc_text = (RAW / "ndrc_industry_education.txt").read_text(encoding="utf-8")
for line in ndrc_text.splitlines():
    match = re.match(r"^\s*(\d{1,2})\s+(.+)$", line)
    if not match:
        continue
    parts = match.group(2).split()
    if len(parts) >= 2:
        add(parts[-1], "ndrc_industry_education", "state")

# 3. Supply chain first + third
import openpyxl
wb = openpyxl.load_workbook(RAW / "supply_first_1.xlsx", read_only=True)
ws = wb["示范企业"]
for row in ws.iter_rows(min_row=4, values_only=True):
    if row and row[1]:
        add(row[1], "mofcom_supply_chain", "state", "logistics")
supply = json.loads((RAW / "mofcom_supply_rows.json").read_text(encoding="utf-8"))
for row in supply:
    if row["batch"] == "third" and len(row["cells"]) >= 2:
        add(row["cells"][1], "mofcom_supply_chain", "state", "logistics")

# 4. Culture base: 20 recognizable companies
culture_names = [
    "北京蓝色光标数据科技股份有限公司", "完美世界控股集团有限公司", "上海米哈游网络科技股份有限公司",
    "上海哔哩哔哩科技有限公司", "上海喜马拉雅科技有限公司", "京东方科技集团股份有限公司",
    "宋城演艺发展股份有限公司", "华强方特文化科技集团股份有限公司", "芒果超媒股份有限公司",
    "北京光线传媒股份有限公司", "浙江华策影视股份有限公司", "中文在线数字出版集团股份有限公司",
    "掌阅科技股份有限公司", "阅文集团", "天津猫眼微影文化传媒有限公司", "北京开心麻花娱乐文化传媒股份有限公司",
    "北京摩登天空文化发展有限公司", "追光人动画设计（北京）有限公司", "杭州玄机科技股份有限公司",
    "杭州电魂网络科技股份有限公司",
]
for name in culture_names:
    add(name, "mofcom_culture_base", "private", "culture")

# 5. Private top 500 (2025)
private = json.loads((RAW / "private_top500.json").read_text(encoding="utf-8"))
for item in private:
    add(item["name"], "private_top500", "private")

# 6. Foreign supplement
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
    add(name, "foreign_supplement", "foreign")

# Dedupe
merged = {}
for row in rows:
    key = row["brandKey"]
    if key in merged:
        existing = merged[key]
        for source in row["sourceLists"]:
            if source not in existing["sourceLists"]:
                existing["sourceLists"].append(source)
        # Ownership precedence: foreign > private > state when same company is in a private list
        if row["ownership"] == "foreign":
            existing["ownership"] = "foreign"
        elif row["ownership"] == "private" and existing["ownership"] != "foreign":
            existing["ownership"] = "private"
        if not existing["officialUrl"] and row["officialUrl"]:
            existing["officialUrl"] = row["officialUrl"]
    else:
        merged[key] = row

pool = list(merged.values())
print("unique pool", len(pool))
print("ownership", Counter(x["ownership"] for x in pool))
print("sources", Counter(s for x in pool for s in x["sourceLists"]))
print("private count", len(private))
DATA.joinpath("raw/pool_v2.json").write_text(json.dumps(pool, ensure_ascii=False, indent=2), encoding="utf-8")
