import re
import urllib.parse
import urllib.request

q = urllib.parse.quote("恒力集团有限公司")
u = "https://baike.baidu.com/item/" + q
req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
r = urllib.request.urlopen(req, timeout=20)
d = r.read().decode("utf-8", "ignore")
print(r.status, len(d), "官网" in d)
print(re.findall(r'https?://[a-z0-9.-]+\.[a-z]{2,}', d)[:20])
print(re.findall(r'href="(https?://[^"]+)"[^>]*>[^<]*官网', d)[:5])
