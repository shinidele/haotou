import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from lxml import html

BLOCKED = [
    "baidu.com", "zhihu.com", "sohu.com", "sina.com.cn", "qq.com", "163.com", "gov.cn",
    "edu.cn", "liepin.com", "zhaopin.com", "51job.com", "zhipin.com", "jobui.com",
    "gaoxiaojob.com", "nowcoder.com", "kanzhun.com", "maimai.cn", "douyin.com",
    "xiaohongshu.com", "weixin.qq.com", "baike.baidu.com", "wikipedia.org", "chinahr.com",
    "58.com", "ganji.com", "tianyancha.com", "qcc.com", "aiqicha.baidu.com", "job5156.com",
    "shixiseng.com", "yingjiesheng.com", "toutiao.com", "thepaper.cn", "cls.cn", "eastmoney.com",
    "so.com", "360.cn", "360.com", "qichacha.com", "qcc.com", "hgcha.com", "zdic.net",
    "hanyuguoxue.com", "xinmin.cn", "iqiyi.com", "youkia.com", "goofish.com", "smartedu.cn",
    "deepseek.com", "maison-shanghai.cn", "capitaleco-pro.com", "bbs.ra2ol.com", "tqcc.cn",
]
DOMAIN_RE = re.compile(r"(?:https?://)?((?:[a-z0-9-]+\.)+[a-z]{2,})", re.I)


def clean(name):
    return re.sub(r"\s+", "", str(name or ""))


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36",
        "Accept-Language": "zh-CN,zh;q=0.9",
    })
    return urllib.request.urlopen(req, timeout=30)


def search_domains(query):
    url = "https://www.so.com/s?q=" + urllib.parse.quote(query)
    text = fetch(url).read().decode("utf-8", "replace")
    doc = html.fromstring(text)
    candidates = []
    for h3 in doc.xpath("//h3"):
        a = h3.xpath(".//a")
        if not a:
            continue
        title = " ".join(a[0].itertext()).strip()
        container = h3.getparent()
        snippet = " ".join(container.itertext()).strip()
        if not title or "反馈" in title:
            continue
        domains = DOMAIN_RE.findall(snippet)
        for host in domains:
            host = host.lower()
            if any(host == b or host.endswith("." + b) for b in BLOCKED):
                continue
            candidates.append({"title": title, "host": host, "snippet": snippet[:250]})
    return candidates


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "荣盛控股集团"
    for query in [name + " 官网"]:
        print(query)
        for item in search_domains(query)[:8]:
            print(item["host"], "|", item["title"])


if __name__ == "__main__":
    main()
