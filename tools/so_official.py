import json
import re
import sys
import urllib.parse
import urllib.request

from lxml import html

BLOCKED = [
    "baidu.com", "zhihu.com", "sohu.com", "sina.com.cn", "qq.com", "163.com", "gov.cn",
    "edu.cn", "liepin.com", "zhaopin.com", "51job.com", "zhipin.com", "jobui.com",
    "gaoxiaojob.com", "nowcoder.com", "kanzhun.com", "maimai.cn", "douyin.com",
    "xiaohongshu.com", "weixin.qq.com", "baike.baidu.com", "wikipedia.org", "chinahr.com",
    "58.com", "ganji.com", "tianyancha.com", "qcc.com", "aiqicha.baidu.com", "job5156.com",
    "shixiseng.com", "yingjiesheng.com", "toutiao.com", "thepaper.cn", "cls.cn", "eastmoney.com",
]


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36",
        "Accept-Language": "zh-CN,zh;q=0.9",
    })
    return urllib.request.urlopen(req, timeout=30)


def resolve(url):
    try:
        response = fetch(url)
        return response.geturl()
    except Exception:
        return url


def main():
    query = sys.argv[1] if len(sys.argv) > 1 else "荣盛控股集团 官网"
    url = "https://www.so.com/s?q=" + urllib.parse.quote(query)
    text = fetch(url).read().decode("utf-8", "replace")
    doc = html.fromstring(text)
    results = []
    for h3 in doc.xpath("//h3"):
        a = h3.xpath(".//a")
        if not a:
            continue
        link = a[0]
        href = link.get("href") or ""
        title = " ".join(link.itertext()).strip()
        if not href.startswith("http"):
            continue
        final = resolve(href)
        host = urllib.parse.urlparse(final).netloc.lower()
        if any(host == b or host.endswith("." + b) for b in BLOCKED):
            continue
        results.append({"title": title, "final": final, "host": host})
    print(json.dumps({"query": query, "results": results[:10]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
