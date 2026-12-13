import json
import urllib.parse
import urllib.request

UA = "Mozilla/5.0"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")

for name in ["恒力集团", "荣盛控股", "魏桥创业", "青山控股", "敬业集团", "宁德时代"]:
    q = urllib.parse.quote(name)
    data = json.loads(get(f"https://searchapi.eastmoney.com/api/suggest/get?input={q}&type=14&token=D43BF722C8E33BDC906FB84D85E326E8"))
    rows = data.get("QuotationCodeTable", {}).get("Data") or []
    print("\n", name, [(x.get("Code"), x.get("Name"), x.get("SecurityTypeName"), x.get("MktNum")) for x in rows[:3]])
    for row in rows[:1]:
        code = row.get("Code")
        market = row.get("MktNum")
        prefix = "SH" if market == "1" else "SZ" if market == "2" else "BJ"
        try:
            profile = json.loads(get(f"https://emweb.securities.eastmoney.com/PC_HSF10/CompanySurvey/PageAjax?code={prefix}{code}"))
            info = (profile.get("jbzl") or [{}])[0]
            print("  web", info.get("ORG_WEB"), "industry", info.get("INDUSTRYCSRC1"), "org", info.get("ORG_NAME"))
        except Exception as exc:
            print("  profile fail", exc)
