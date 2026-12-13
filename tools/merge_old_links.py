import json
import re
from pathlib import Path

DATA = Path("data")
RAW = DATA / "raw"
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
old = json.loads((RAW / "old_companies.json").read_text(encoding="utf-8"))

CITY = ["北京", "上海", "天津", "重庆", "河北", "山西", "辽宁", "吉林", "黑龙江", "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南", "湖北", "湖南", "广东", "广西", "海南", "四川", "贵州", "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆", "内蒙古"]
SUFFIX = ["股份有限公司", "有限责任公司", "有限公司", "集团有限公司", "集团", "公司"]
GEN = ["网络科技", "数据科技", "文化科技", "信息科技", "智能科技", "科技", "文化", "传媒", "发展", "投资", "控股", "股份", "集团", "公司", "有限", "责任"]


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


old_map = {key(c["name"]): c for c in old}
added = 0
for company in companies:
    if company.get("careersUrl"):
        continue
    k = key(company["name"])
    match = old_map.get(k)
    if not match:
        for ok, oc in old_map.items():
            if k and ok and (k in ok or ok in k) and min(len(k), len(ok)) >= 2:
                match = oc
                break
    if match and match.get("url"):
        company["careersUrl"] = match["url"]
        company["linkType"] = "careers"
        company["status"] = "linked"
        company["linkEvidence"] = {"source": "old_haotou", "matched": match["name"]}
        added += 1

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("added", added, "with careers", sum(1 for c in companies if c.get("careersUrl")))
