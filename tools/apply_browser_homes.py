import json
from datetime import date
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
today = date.today().isoformat()

homes = {
    "国家开发投资集团有限公司", "中国农业发展集团有限公司", "浙江恒逸集团有限公司",
    "珠海格力电器股份有限公司", "江苏新长江实业集团有限公司", "广西南丹南方金属有限公司",
    "内蒙古伊泰集团有限公司", "广东德赛集团有限公司", "新华锦集团有限公司",
    "安徽楚江科技新材料股份有限公司", "奔驰",
}
verified = {
    "日照钢铁控股集团有限公司", "山东科达集团有限公司", "阿特斯阳光电力集团股份有限公司",
    "宝马", "英特尔", "思科",
}

count = 0
for company in companies:
    if company["name"] in homes:
        company["linkType"] = "official_home"
        company["status"] = "verified"
        company["lastVerifiedAt"] = today
        count += 1
    elif company["name"] in verified:
        company["linkType"] = "careers"
        company["status"] = "verified"
        company["lastVerifiedAt"] = today
        count += 1

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("updated", count)
print("verified", sum(1 for c in companies if c.get("status") == "verified"))
print("review", sum(1 for c in companies if c.get("status") == "review"))
