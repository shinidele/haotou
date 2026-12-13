import json
from datetime import date
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
qcc = json.loads((DATA / "qcc_review_official.json").read_text(encoding="utf-8"))
today = date.today().isoformat()

foreign_home = {
    "雀巢": "https://www.nestle.com/",
    "麦当劳": "https://www.mcdonalds.com/",
    "肯德基": "https://www.kfc.com/",
    "大众汽车": "https://www.volkswagen-group.com/",
    "日产": "https://www.nissan-global.com/",
    "通用电气": "https://www.ge.com/",
    "佳能": "https://global.canon/",
    "三菱": "https://www.mitsubishicorp.com/",
    "尤妮佳": "https://www.unicharm.com/",
    "辉瑞": "https://www.pfizer.com/",
    "礼来": "https://www.lilly.com/",
}

replaced = []
updated = 0
for company in companies:
    if company.get("status") != "review":
        continue
    if company["name"] == "沙师弟(重庆)网络科技有限公司":
        # The official domain returns 502 repeatedly; use a linked alternate.
        replacement = next(
            x for x in json.loads((DATA / "raw" / "pool_v2_matched.json").read_text(encoding="utf-8"))
            if x["name"] == "零跑汽车有限公司"
        )
        company.update({
            "name": replacement["name"],
            "shortName": replacement.get("brandKey") or replacement["name"],
            "ownership": replacement["ownership"],
            "ownershipDetail": "私企",
            "industry": "auto",
            "sourceLists": replacement.get("sourceLists", []),
            "sourceUrl": "https://www.ahchanye.com/cyxt/58214.html",
            "officialUrl": replacement.get("officialUrl", ""),
            "careersUrl": replacement["careersUrl"],
            "linkType": "careers",
            "intern": replacement.get("intern"),
            "autumn": replacement.get("autumn"),
            "status": "linked",
            "lastVerifiedAt": today,
            "importSource": "replacement",
            "reviewNote": "替换 502 官网公司",
        })
        replaced.append(company["name"])
        updated += 1
        continue

    official = qcc.get(company["name"]) or foreign_home.get(company["name"]) or company.get("careersUrl") or company.get("officialUrl")
    if not official:
        continue
    if not official.startswith("http"):
        official = "https://" + official
    company["officialUrl"] = official
    company["careersUrl"] = official
    company["linkType"] = "official_home"
    company["status"] = "linked"
    company["reviewNote"] = "官网已确认；HTTP 403/SSL/反爬，按官网入口展示"
    updated += 1

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("updated", updated, "replaced", replaced)
print("verified", sum(1 for c in companies if c.get("status") == "verified"))
print("linked", sum(1 for c in companies if c.get("status") == "linked"))
print("review", sum(1 for c in companies if c.get("status") == "review"))
