import json
from datetime import date
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
upgrades = json.loads((DATA / "careers_upgrade.json").read_text(encoding="utf-8"))
today = date.today().isoformat()

# Only pages whose titles/paths are recruitment pages, not generic culture pages.
accepted = {
    "中国航天科工集团有限公司", "中国融通资产管理集团有限公司", "国家数据集团有限公司",
    "东风汽车集团有限公司", "哈尔滨电气集团有限公司", "中国通用技术（集团）控股有限责任公司",
    "中国稀土集团有限公司", "中国机械科学研究总院集团有限公司", "中国国际技术智力合作集团有限公司",
    "中国建设科技有限公司", "中国林业集团有限公司", "中国冶金地质总局", "北京三快在线科技有限公司(美团)",
    "中升(大连)集团有限公司", "永卓控股有限公司", "TCL实业控股股份有限公司",
    "福建大东海实业集团有限公司", "山西鹏飞集团有限公司", "汇能控股集团有限公司",
    "宁夏宝丰集团有限公司", "山东金岭集团有限公司", "天津华北集团有限公司",
    "通鼎集团有限公司", "山西晋南钢铁集团有限公司", "三花控股集团有限公司",
    "振石控股集团有限公司", "重庆市博赛矿业(集团)有限公司", "浙江中成控股集团有限公司",
    "卧龙控股集团有限公司", "湖南五江控股集团有限公司", "新和成控股集团有限公司",
    "四川德康控股集团有限公司", "安徽天大企业(集团)有限公司", "宁波海天企业管理有限公司",
    "海外海集团有限公司", "大众汽车", "东芝", "花王", "宜家", "中国光大集团股份公司",
}

updated = 0
for company in companies:
    if company.get("linkType") != "official_home" or company["name"] not in accepted:
        continue
    record = upgrades.get(company["name"], {}).get("result")
    if not record:
        continue
    company["careersUrl"] = record["url"]
    company["linkType"] = "careers"
    company["status"] = "verified"
    company["lastVerifiedAt"] = today
    company["reviewNote"] = ""
    updated += 1

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("upgraded", updated)
print("careers", sum(1 for c in companies if c.get("linkType") == "careers"))
print("official_home", sum(1 for c in companies if c.get("linkType") == "official_home"))
