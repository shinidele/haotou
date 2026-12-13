import re
import urllib.parse
import urllib.request

query = "中国核工业集团 招聘官网"
url = "https://www.bing.com/search?q=" + urllib.parse.quote(query) + "&setlang=zh-CN"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"})
response = urllib.request.urlopen(req, timeout=30)
html = response.read().decode("utf-8", "ignore")
print(response.status, len(html))
print(re.findall(r'<h2[^>]*>\s*<a[^>]*href="([^"]+)"', html)[:10])
print(re.findall(r'<cite[^>]*>(.*?)</cite>', html)[:10])
