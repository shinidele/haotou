import json
from datetime import date
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
today = date.today().isoformat()

# 302 ATS links: browser confirmed 200 with company-specific titles.
ats = [
    "普华永道", "传化集团有限公司", "农夫山泉股份有限公司", "唯品会(中国)有限公司",
    "宁德时代新能源科技股份有限公司", "广东领益智造股份有限公司", "新城控股集团股份有限公司",
    "晶科能源股份有限公司", "汇通达网络股份有限公司", "江苏满运软件科技有限公司",
    "申通快递有限公司", "禾丰食品股份有限公司", "阳光电源股份有限公司",
]

# 404 pages replaced with an official homepage/careers page.
fixes = {
    "东芝": ("https://www.global.toshiba/ww.html", "official_home", "verified"),
    "宜家": ("https://www.ikea.com/global/en/", "official_home", "verified"),
    "富士胶片": ("https://global.fujifilm.com/en", "official_home", "verified"),
    "尼康": ("https://www.nikon.com/", "official_home", "verified"),
    "花王": ("https://www.kao.com/global/en/", "official_home", "verified"),
    "阳狮": ("https://www.publicisgroupe.com/en", "official_home", "verified"),
    "北京蓝色光标数据科技集团股份有限公司": ("https://bluefocus.jobs.feishu.cn/", "careers", "verified"),
    "福建大东海实业集团有限公司": ("https://www.ddh.cn/", "official_home", "verified"),
    "东风汽车集团有限公司": ("https://www.dfmc.com.cn/", "official_home", "verified"),
    "深圳海王集团股份有限公司": ("https://www.neptunus.com.cn/", "official_home", "verified"),
    "辉瑞": ("https://www.pfizer.com/", "official_home", "review"),
    "阿特斯阳光电力集团股份有限公司": ("http://cn.csisolar.com/aboutus/#career", "careers", "review"),
}

count = 0
for company in companies:
    if company["name"] in ats:
        company["status"] = "verified"
        company["lastVerifiedAt"] = today
        count += 1
    if company["name"] in fixes:
        url, link_type, status = fixes[company["name"]]
        company["careersUrl"] = url
        company["officialUrl"] = url
        company["linkType"] = link_type
        company["status"] = status
        company["lastVerifiedAt"] = today
        if company["name"] == "辉瑞":
            company["reviewNote"] = "官网 403，浏览器可访问但拒绝脚本"
        count += 1

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("updated", count)
print("verified", sum(1 for c in companies if c.get("status") == "verified"))
print("review", sum(1 for c in companies if c.get("status") == "review"))
