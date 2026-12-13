import json
import re
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
industries = json.loads((DATA / "industries.json").read_text(encoding="utf-8"))

source_labels = {
    "sasac_central_soe": "国务院国资委央企名录",
    "private_top500": "2025 中国民营企业 500 强",
    "foreign_supplement": "重点外商投资企业补充名单",
}
ownership_labels = {"state": "央国企", "private": "私企", "foreign": "外企"}
ownership_colors = {"state": "#B42318", "private": "#1D4ED8", "foreign": "#0F766E"}


def mark(name):
    value = re.sub(r"^中国", "", name)
    value = re.sub(r"[（(].*", "", value)
    return value[:1] or name[:1]


frontend = []
for index, company in enumerate(companies, start=1):
    source = company["sourceLists"][0] if company.get("sourceLists") else ""
    link_type = company.get("linkType") or "official_home"
    frontend.append({
        "id": company["id"],
        "name": company["name"],
        "shortName": company.get("shortName", company["name"]),
        "mark": mark(company["name"]),
        "brand": ownership_colors.get(company["ownership"], "#64748B"),
        "industry": company["industry"],
        "ownership": company["ownership"],
        "ownershipDetail": company.get("ownershipDetail", ownership_labels.get(company["ownership"], "")),
        "intern": bool(company.get("intern")),
        "autumn": bool(company.get("autumn")),
        "url": company.get("careersUrl") or company.get("officialUrl") or "",
        "officialUrl": company.get("officialUrl") or "",
        "linkType": link_type,
        "source": source,
        "sourceLabel": source_labels.get(source, "国家名单"),
        "status": company.get("status", "linked"),
        "lastCheckStatus": company.get("lastCheckStatus"),
        "lastCheckedAt": company.get("lastCheckedAt"),
        "lastVerifiedAt": company.get("lastVerifiedAt"),
        "order": index,
    })

payload = {
    "industries": industries,
    "companies": frontend,
    "meta": {
        "total": len(frontend),
        "industries": len(industries),
        "ownership": 3,
        "updatedAt": "2026.12",
        "note": "500 家全部有官方入口；%d 家核验通过，%d 家官网入口（HTTP 反爬/SSL），%d 家待复核。" % (
            sum(1 for c in companies if c.get("status") == "verified"),
            sum(1 for c in companies if c.get("status") == "linked"),
            sum(1 for c in companies if c.get("status") == "review"),
        )
    }
}
Path("assets/data.js").write_text(
    "window.HAOTOU_DATA = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n",
    encoding="utf-8",
)
print("companies", len(frontend))
