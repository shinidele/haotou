import argparse
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

from lxml import html

DATA = Path("data")
CACHE_PATH = DATA / "raw" / "bing_cache.json"
CACHE = json.loads(CACHE_PATH.read_text(encoding="utf-8")) if CACHE_PATH.exists() else {}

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
]
BLOCKED_HOSTS = [
    "baidu.com", "baike.baidu.com", "zhihu.com", "sohu.com", "sina.com.cn", "sina.cn",
    "qq.com", "163.com", "gov.cn", "edu.cn", "liepin.com", "zhaopin.com", "51job.com",
    "boss.com", "nowcoder.com", "kanzhun.com", "maimai.cn", "douyin.com", "xiaohongshu.com",
    "weixin.qq.com", "wikipedia.org", "chinahr.com", "58.com", "ganji.com", "tianyancha.com",
    "qcc.com", "aiqicha.baidu.com", "chinawuliu.com.cn", "mofcom.gov.cn", "people.com.cn",
    "xinhuanet.com", "cctv.com", "thepaper.cn", "jiemian.com", "yicai.com", "cls.cn",
    "eastmoney.com", "10jqka.com.cn", "jinliqiuzhi.com", "yingjiesheng.com", "shixiseng.com",
    "toutiao.com", "baijiahao.baidu.com", "ifeng.com", "36kr.com", "huxiu.com", "csdn.net",
    "github.com", "gitee.com", "zhihu.com", "bilibili.com", "douban.com",
    "gaoxiaojob.com", "jobui.com", "zhipin.com", "lagou.com", "shixiseng.com",
]
ATS_HOSTS = [
    "zhiye.com", "mokahr.com", "hotjob.cn", "iguopin.com", "feishu.cn", "workday.com",
    "myworkdayjobs.com", "taleo.net", "successfactors.com", "beisen.com", "dayee.com",
    "career", "careers", "jobs", "job", "hr", "zhaopin", "campus", "recruit",
]
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"


def clean(name):
    return re.sub(r"\s+", "", str(name or "")).strip("，,。;；")


def remove_prefix(name):
    for prefix in CITY_PREFIXES:
        if name.startswith(prefix) and len(name) > len(prefix) + 2:
            return name[len(prefix):]
    return name


def aliases(name):
    name = clean(name)
    name = re.sub(r"（[^）]*）", "", name)
    base = remove_prefix(name)
    for suffix in LEGAL_SUFFIXES:
        if base.endswith(suffix):
            base = base[: -len(suffix)]
            break
    brand = base
    for token in GENERIC_TOKENS:
        if brand.endswith(token) and len(brand) - len(token) >= 2:
            brand = brand[: -len(token)]
            break
    values = [brand, base, name]
    result = []
    for value in values:
        value = value.strip()
        if len(value) >= 2 and value not in result:
            result.append(value)
    return result


def bing(query):
    if query in CACHE:
        return CACHE[query]
    url = "https://cn.bing.com/search?q=" + urllib.parse.quote(query) + "&mkt=zh-CN&setlang=zh-CN"
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept-Language": "zh-CN,zh;q=0.9",
    })
    try:
        response = urllib.request.urlopen(req, timeout=25)
        text = response.read().decode("utf-8", "replace")
    except Exception as exc:
        return {"error": str(exc), "results": []}
    doc = html.fromstring(text)
    results = []
    for li in doc.xpath('//li[contains(@class,"b_algo")]'):
        anchors = li.xpath(".//h2/a")
        if not anchors:
            continue
        a = anchors[0]
        results.append({
            "title": " ".join(a.itertext()).strip(),
            "url": a.get("href"),
            "snippet": " ".join(li.xpath("string(.//p)").split()),
        })
    CACHE[query] = {"results": results}
    return CACHE[query]


def host_of(url):
    try:
        return urllib.parse.urlparse(url).netloc.lower()
    except Exception:
        return ""


def brand_token(name):
    name = clean(name)
    name = re.sub(r"（[^）]*）", "", name)
    base = remove_prefix(name)
    for suffix in LEGAL_SUFFIXES:
        if base.endswith(suffix):
            base = base[: -len(suffix)]
            break
    if base.startswith("中国"):
        base = base[2:]
    for token in GENERIC_TOKENS:
        if base.endswith(token) and len(base) - len(token) >= 2:
            base = base[: -len(token)]
            break
    return base if len(base) >= 2 else ""


def score_result(result, official_host, token):
    url = result.get("url") or ""
    host = host_of(url)
    text = (result.get("title") or "") + " " + (result.get("snippet") or "")
    score = 0
    if any(host == blocked or host.endswith("." + blocked) for blocked in BLOCKED_HOSTS):
        return -100
    official_match = bool(official_host) and (
        host == official_host or host.endswith("." + official_host) or official_host.endswith("." + host)
    )
    ats_match = any(name in host for name in ATS_HOSTS)
    if not official_match and not ats_match:
        return -100
    token_match = bool(token) and (token in text or token in url)
    if official_match:
        score += 12
    if ats_match:
        score += 7
    if any(name in url.lower() for name in ["career", "campus", "job", "zhaopin", "join", "recruit", "intern"]):
        score += 5
    if re.search(r"招聘|人才|校园|校招|秋招|实习|应届", text):
        score += 3
    if "招聘官网" in text or "校园招聘" in text:
        score += 2
    if token_match:
        score += 5
    elif not official_match:
        score -= 20
    if host.count(".") >= 2:
        score += 1
    return score


def choose(result, name):
    official_host = host_of(result.get("officialUrl") or "")
    token = brand_token(name)
    scored = []
    for item in result.get("results", []):
        score = score_result(item, official_host, token)
        if score >= 5:
            scored.append((score, item))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[0][1] if scored else None


def choose_official(candidate):
    official_host = host_of(candidate.get("officialUrl") or "")
    token = brand_token(candidate["name"])
    best = None
    best_score = 0
    for alias in aliases(candidate["name"])[:2]:
        data = bing(alias + " 官网")
        for item in data.get("results", []):
            url = item.get("url") or ""
            host = host_of(url)
            text = (item.get("title") or "") + " " + (item.get("snippet") or "")
            if any(host == blocked or host.endswith("." + blocked) for blocked in BLOCKED_HOSTS):
                continue
            if re.search(r"百科|新闻|资讯|招聘|人才|校园|实习|贴吧|问答", text):
                continue
            official_match = bool(official_host) and (
                host == official_host or host.endswith("." + official_host) or official_host.endswith("." + host)
            )
            token_match = bool(token) and token in text
            score = 0
            if official_match:
                score += 10
            if token_match:
                score += 5
            if host.count(".") >= 1 and not host.count(".") >= 3:
                score += 1
            if score > best_score:
                best_score = score
                best = item
        if best:
            break
    if best:
        return best
    return None


def infer_flags(item):
    if not item:
        return None, None
    text = ((item.get("title") or "") + " " + (item.get("snippet") or "") + " " + (item.get("url") or "")).lower()
    autumn = bool(re.search(r"校园招聘|校招|秋招|应届|campus", text))
    intern = bool(re.search(r"实习|intern", text))
    return intern, autumn


def link_type(item):
    if not item:
        return "unverified"
    url = (item.get("url") or "").lower()
    host = host_of(url)
    if any(token in host for token in ATS_HOSTS) or any(token in url for token in ["career", "campus", "job", "zhaopin", "join", "recruit", "intern"]):
        return "careers"
    return "official_talent"


def enrich(candidate):
    official_host = host_of(candidate.get("officialUrl") or "")
    for alias in aliases(candidate["name"]):
        for suffix in [" 招聘", " 校园招聘"]:
            query = alias + suffix
            data = bing(query)
            item = choose({
                "officialUrl": candidate.get("officialUrl"),
                "results": data.get("results", []),
            }, candidate["name"])
            if item:
                intern, autumn = infer_flags(item)
                return {
                    "careersUrl": item["url"],
                    "linkType": link_type(item),
                    "intern": intern,
                    "autumn": autumn,
                    "linkEvidence": {"query": query, "title": item.get("title"), "snippet": item.get("snippet")},
                }
            time.sleep(0.4)
    if candidate.get("officialUrl"):
        return {
            "careersUrl": candidate["officialUrl"],
            "linkType": "official_home",
            "intern": None,
            "autumn": None,
            "linkEvidence": {"query": None, "title": "名单官网兜底", "snippet": ""},
        }
    official = choose_official(candidate)
    if official:
        return {
            "careersUrl": official["url"],
            "linkType": "official_home",
            "intern": None,
            "autumn": None,
            "linkEvidence": {"query": "官网", "title": official.get("title"), "snippet": official.get("snippet")},
        }
    return {"careersUrl": "", "linkType": "unverified", "intern": None, "autumn": None, "linkEvidence": {}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--output", default="data/raw/enriched_test.json")
    args = parser.parse_args()

    candidates = json.loads((DATA / "candidates.json").read_text(encoding="utf-8"))
    # prioritize state/foreign and private culture with radar matches
    pool = [c for c in candidates if c["ownership"] in ("state", "foreign")]
    private = [c for c in candidates if c["ownership"] == "private"]
    pool.extend(private[: max(0, 500 - len(pool))])
    batch = pool[args.offset: args.offset + args.limit]

    output = []
    for index, candidate in enumerate(batch, start=1):
        item = enrich(candidate)
        candidate.update(item)
        output.append(candidate)
        print(f"[{index}/{len(batch)}] {candidate['name']} -> {candidate['careersUrl']} ({candidate['linkType']})")
        if index % 5 == 0:
            Path(args.output).write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
            CACHE_PATH.write_text(json.dumps(CACHE, ensure_ascii=False, indent=2), encoding="utf-8")

    Path(args.output).write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    CACHE_PATH.write_text(json.dumps(CACHE, ensure_ascii=False, indent=2), encoding="utf-8")
    print("done", len(output))


if __name__ == "__main__":
    main()
