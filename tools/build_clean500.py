import json
import re
from collections import Counter
from pathlib import Path

DATA = Path("data")
RAW = DATA / "raw"

CITY = ["北京", "上海", "天津", "重庆", "河北", "山西", "辽宁", "吉林", "黑龙江", "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南", "湖北", "湖南", "广东", "广西", "海南", "四川", "贵州", "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆", "内蒙古"]
SUFFIX = ["股份有限公司", "有限责任公司", "有限公司", "集团有限公司", "集团", "公司"]
GEN = ["网络科技", "数据科技", "文化科技", "信息科技", "智能科技", "科技", "文化", "传媒", "发展", "投资", "控股", "股份", "集团", "公司", "有限", "责任", "产业", "实业"]


def key(name):
    name = re.sub(r"\s+", "", str(name or ""))
    name = re.sub(r"[（(][^）)]*[）)]", "", name)
    for p in CITY:
        if name.startswith(p) and len(name) > len(p) + 2:
            name = name[len(p):]
            break
    if name.startswith("中国") and len(name) > 2:
        name = name[2:]
    for s in SUFFIX:
        if name.endswith(s):
            name = name[: -len(s)]
            break
    for g in GEN:
        if name.endswith(g) and len(name) - len(g) >= 2:
            name = name[: -len(g)]
            break
    return name


sasac = json.loads((RAW / "sasac_central_soes.json").read_text(encoding="utf-8"))
by_rank = {x["rank"]: x for x in sasac}
by_rank[51] = {"rank": 51, "name": "中国南水北调集团有限公司", "officialUrl": "http://www.csnwd.com.cn/"}
private = json.loads((RAW / "private_top500.json").read_text(encoding="utf-8"))
pool = json.loads((RAW / "pool_v2_matched.json").read_text(encoding="utf-8"))
old = json.loads((RAW / "old_companies.json").read_text(encoding="utf-8"))

pool_by_key = {}
for row in pool:
    pool_by_key.setdefault(key(row["name"]), row)
old_by_key = {key(c["name"]): c for c in old}

foreign_names = [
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

selected = []
seen = set()

for rank in range(1, 102):
    item = by_rank.get(rank)
    if not item:
        continue
    k = key(item["name"])
    if k in seen:
        continue
    seen.add(k)
    selected.append({
        "name": item["name"], "shortName": k, "ownership": "state",
        "sourceLists": ["sasac_central_soe"], "officialUrl": item["officialUrl"], "sourceRank": rank,
    })

for item in private:
    if len(selected) >= 101 + 323:
        break
    k = key(item["name"])
    if k in seen:
        continue
    seen.add(k)
    selected.append({
        "name": item["name"], "shortName": k, "ownership": "private",
        "sourceLists": ["private_top500"], "officialUrl": "", "sourceRank": item["rank"],
    })

for name in foreign_names:
    k = key(name)
    if k in seen:
        continue
    seen.add(k)
    selected.append({
        "name": name, "shortName": k, "ownership": "foreign",
        "sourceLists": ["foreign_supplement"], "officialUrl": "", "sourceRank": None,
    })

# if duplicates reduced count, add next private
if len(selected) < 500:
    for item in private:
        if len(selected) >= 500:
            break
        k = key(item["name"])
        if k in seen:
            continue
        seen.add(k)
        selected.append({
            "name": item["name"], "shortName": k, "ownership": "private",
            "sourceLists": ["private_top500"], "officialUrl": "", "sourceRank": item["rank"],
        })

selected = selected[:500]

for index, row in enumerate(selected, start=1):
    row["id"] = f"c{index:03d}"
    row["ownershipDetail"] = {"state": "央国企", "private": "私企", "foreign": "外企"}[row["ownership"]]
    row["industry"] = "other"
    match = pool_by_key.get(key(row["name"]))
    row["careersUrl"] = match.get("careersUrl", "") if match else ""
    row["linkType"] = "careers" if row["careersUrl"] else "unverified"
    row["intern"] = match.get("intern") if match else None
    row["autumn"] = match.get("autumn") if match else None
    row["officialUrl"] = row.get("officialUrl") or (match.get("officialUrl", "") if match else "")
    old_match = old_by_key.get(key(row["name"]))
    if not row["careersUrl"] and old_match:
        row["careersUrl"] = old_match["url"]
        row["linkType"] = "careers"
    if row["linkType"] == "careers" and not row.get("careersUrl"):
        row["linkType"] = "unverified"
    row["status"] = "linked" if row["careersUrl"] else "candidate"
    row["lastVerifiedAt"] = None

DATA.joinpath("companies.json").write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8")
print("selected", len(selected), Counter(x["ownership"] for x in selected))
print("with careers", sum(1 for x in selected if x["careersUrl"]))
