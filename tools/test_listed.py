import gzip
import json
import urllib.parse
import urllib.request

UA = "Mozilla/5.0"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
    r = urllib.request.urlopen(req, timeout=20)
    d = r.read()
    if r.headers.get("content-encoding") == "gzip":
        d = gzip.decompress(d)
    return d.decode("utf-8", "ignore")

for name in ["伊利", "双汇", "格力电器", "传音", "亿纬锂能", "欣旺达", "均胜", "福耀", "小鹏", "安踏", "晶澳", "阿特斯", "爱施德", "韵达", "中伟", "申洲", "森马", "骆驼", "雅迪", "石药"]:
    q = urllib.parse.quote(name)
    try:
        data = json.loads(get("https://searchapi.eastmoney.com/api/suggest/get?input=" + q + "&type=14&token=D43BF722C8E33BDC906FB84D85E326E8"))
        rows = data.get("QuotationCodeTable", {}).get("Data") or []
        print(name, [(x["Code"], x["Name"], x["MktNum"]) for x in rows[:3]])
    except Exception as exc:
        print(name, "FAIL", exc)
