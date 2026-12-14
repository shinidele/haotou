import json
from collections import Counter
from datetime import date
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
TODAY = date.today().isoformat()

replacements = {
    "东风汽车集团有限公司": ("https://dfmc.hotjob.cn/", "https://dfmc.hotjob.cn/", "linked"),
    "福建大东海实业集团有限公司": ("https://www.ddh.cn/employ/13.html", "https://www.ddh.cn/employ/13.html", "verified"),
    "北京蓝色光标数据科技集团股份有限公司": ("https://bluefocus.jobs.feishu.cn/campus2025", "https://bluefocus.jobs.feishu.cn/campus2025", "verified"),
    "尼康": ("https://job.axol.jp/qd/c/nikon/job/list", "https://job.axol.jp/qd/c/nikon/job/list", "verified"),
    "东芝": ("https://www.global.toshiba/jp/recruit/corporate/newgraduates/information/base.html", "https://www.global.toshiba/jp/recruit/corporate/newgraduates/information/base.html", "verified"),
    "花王": ("https://www.kao-recruit.jp/", "https://www.kao-recruit.jp/", "verified"),
    "宜家": ("https://jobs.ikea.com/en", "https://jobs.ikea.com/en", "verified"),
}

changed = []
for company in companies:
    if company.get("lastCheckStatus") != 404:
        continue
    for name, (url, final, status) in replacements.items():
        if name == company["name"] or name in company["name"]:
            company["careersUrl"] = url
            company["linkType"] = "careers"
            company["status"] = status
            company["lastCheckStatus"] = 200 if status == "verified" else None
            company["lastCheckedAt"] = TODAY
            company["lastVerifiedAt"] = TODAY if status == "verified" else None
            changed.append((company["name"], url, status))
            break

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("changed", len(changed))
for item in changed:
    print(item)
print("status", Counter(c.get("status") for c in companies))
print("404", Counter(c.get("lastCheckStatus") for c in companies).get(404))
