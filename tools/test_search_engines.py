import re
import urllib.parse
import urllib.request

query = "中国核工业集团 招聘官网"
engines = {
    "ddg": "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query),
    "bing_cn": "https://cn.bing.com/search?q=" + urllib.parse.quote(query) + "&mkt=zh-CN&setlang=zh-CN",
    "sogou": "https://www.sogou.com/web?query=" + urllib.parse.quote(query),
}
for name, url in engines.items():
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        })
        response = urllib.request.urlopen(req, timeout=30)
        html = response.read().decode("utf-8", "ignore")
        print("\n==", name, response.status, len(html), "==")
        print(re.findall(r'result__a[^>]*href="([^"]+)"', html)[:5])
        print(re.findall(r'<h2[^>]*>\s*<a[^>]*href="([^"]+)"', html)[:5])
        print(re.findall(r'<h3[^>]*>\s*<a[^>]*href="([^"]+)"', html)[:5])
        print(html[:200].replace("\n", " "))
    except Exception as exc:
        print(name, "FAIL", exc)
