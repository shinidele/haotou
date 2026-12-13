import gzip
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

DATA = Path("data")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"
CACHE_PATH = DATA / "raw" / "eastmoney_cache.json"
CACHE = json.loads(CACHE_PATH.read_text(encoding="utf-8")) if CACHE_PATH.exists() else {}

CITY = ["北京", "上海", "天津", "重庆", "河北", "山西", "辽宁", "吉林", "黑龙江", "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南", "湖北", "湖南", "广东", "广西", "海南", "四川", "贵州", "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆", "内蒙古"]
SUFFIX = ["股份有限公司", "有限责任公司", "有限公司", "集团有限公司", "集团", "公司"]


def base_name(name):
    name = re.sub(r"\s+", "", str(name or ""))
    name = re.sub(r"[（(][^）)]*[）)]", "", name)
    for p in CITY:
        if name.startswith(p) and len(name) > len(p) + 2:
            name = name[len(p):]
            break
    for s in SUFFIX:
        if name.endswith(s):
            name = name[: -len(s)]
            break
    return name


def aliases(name):
    raw = re.sub(r"\s+", "", str(name or ""))
    paren = re.findall(r"[（(]([^）)]*)[）)]", raw)
    base = base_name(raw)
    brand = base
    tokens = ["新能源科技", "网络科技", "信息科技", "数据科技", "智能科技", "科技", "实业", "投资", "发展", "产业", "控股", "股份", "集团"]
    changed = True
    while changed:
        changed = False
        for token in tokens:
            if brand.endswith(token) and len(brand) - len(token) >= 2:
                brand = brand[: -len(token)]
                changed = True
                break
    values = []
    for value in paren + [brand, base, raw]:
        value = value.strip()
        if len(value) >= 2 and value not in values:
            values.append(value)
    return values


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Accept-Encoding": "gzip",
    })
    response = urllib.request.urlopen(req, timeout=20)
    data = response.read()
    if response.headers.get("content-encoding") == "gzip":
        data = gzip.decompress(data)
    return data.decode("utf-8", "replace")


def suggest(name):
    key = "suggest:" + name
    if key in CACHE:
        return CACHE[key]
    url = "https://searchapi.eastmoney.com/api/suggest/get?input=" + urllib.parse.quote(name) + "&type=14&token=D43BF722C8E33BDC906FB84D85E326E8"
    try:
        data = json.loads(fetch(url))
        rows = data.get("QuotationCodeTable", {}).get("Data") or []
    except Exception:
        rows = []
    CACHE[key] = rows
    return rows


def profile(code, market):
    prefix = {"1": "SH", "0": "SZ", "2": "BJ"}.get(str(market), "SH")
    key = "profile:" + prefix + code
    if key in CACHE:
        return CACHE[key]
    url = f"https://emweb.securities.eastmoney.com/PC_HSF10/CompanySurvey/PageAjax?code={prefix}{code}"
    try:
        data = json.loads(fetch(url))
        info = (data.get("jbzl") or [{}])[0]
    except Exception:
        info = {}
    CACHE[key] = info
    return info


def industry_from_csrc(csrc):
    csrc = csrc or ""
    if "金融" in csrc:
        return "finance"
    if "医药" in csrc:
        return "health"
    if "汽车" in csrc:
        return "auto"
    if "房地产" in csrc or "建筑" in csrc:
        return "construction"
    if "信息传输" in csrc or "软件" in csrc:
        return "internet"
    if "计算机" in csrc or "通信" in csrc or "电子" in csrc:
        return "electronics"
    if "电力" in csrc or "燃气" in csrc or "化学" in csrc or "石油" in csrc:
        return "energy"
    if "交通运输" in csrc or "仓储" in csrc or "邮政" in csrc:
        return "logistics"
    if "农" in csrc or "牧" in csrc or "渔" in csrc:
        return "agriculture"
    if "文化" in csrc or "体育" in csrc or "娱乐" in csrc:
        return "culture"
    if "批发" in csrc or "零售" in csrc:
        return "consumer"
    return "manufacturing"


def find_career_link(web):
    if not web:
        return ""
    if not web.startswith("http"):
        web = "https://" + web
    try:
        html = fetch(web)
    except Exception:
        return ""
    for match in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        href, text = match.group(1), re.sub(r"<[^>]+>", "", match.group(2))
        if re.search(r"招聘|人才|加入我们|career|job|join|zhaopin|recruit", text + " " + href, re.I):
            return urllib.parse.urljoin(web, href)
    return ""


def choose(rows, company_name):
    names = aliases(company_name)
    scored = []
    for row in rows:
        name = row.get("Name") or ""
        code = row.get("Code") or ""
        market = row.get("MktNum")
        if not code or not name:
            continue
        if not any(alias and len(alias) >= 2 and alias in name for alias in names):
            continue
        score = 0
        if name == company_name:
            score += 20
        if any(alias == name for alias in names):
            score += 8
        if any(alias and alias in name for alias in names):
            score += 5
        if row.get("SecurityTypeName", "").endswith("A"):
            score += 3
        scored.append((score, row))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[0][1] if scored and scored[0][0] >= 3 else None


def main():
    companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
    todo = [c for c in companies if not c.get("careersUrl")]
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    mode = sys.argv[2] if len(sys.argv) > 2 else ""
    if mode in ("private", "state", "foreign"):
        todo = [c for c in todo if c["ownership"] == mode]
    if limit:
        todo = todo[:limit]
    print("todo", len(todo))
    for index, company in enumerate(todo, start=1):
        rows = []
        for alias in aliases(company["name"]):
            rows = suggest(alias)
            if rows:
                break
        row = choose(rows, company["name"])
        if not row:
            print(index, company["name"], "no stock")
            continue
        info = profile(row["Code"], row.get("MktNum"))
        org_name = info.get("ORG_NAME") or ""
        if org_name and not any(alias in org_name for alias in aliases(company["name"])):
            print(index, company["name"], "name mismatch", row.get("Name"), org_name)
            continue
        web = (info.get("ORG_WEB") or "").strip()
        if not web:
            print(index, company["name"], "no web")
            continue
        if not web.startswith("http"):
            web = "https://" + web
        company["officialUrl"] = web
        company["industry"] = industry_from_csrc(info.get("INDUSTRYCSRC1"))
        career = find_career_link(web)
        if career:
            company["careersUrl"] = career
            company["linkType"] = "careers"
        else:
            company["careersUrl"] = web
            company["linkType"] = "official_home"
        company["status"] = "linked"
        company["sourceCompany"] = info.get("ORG_NAME") or row.get("Name")
        print(index, company["name"], "->", company["careersUrl"], company["linkType"])
        if index % 10 == 0:
            DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
            CACHE_PATH.write_text(json.dumps(CACHE, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(0.15)
    DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
    CACHE_PATH.write_text(json.dumps(CACHE, ensure_ascii=False, indent=2), encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
