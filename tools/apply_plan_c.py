import json
from collections import Counter
from datetime import date
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
expansion = json.loads((DATA / "expansion_candidates.json").read_text(encoding="utf-8"))
radar = json.loads((DATA / "radar_129.json").read_text(encoding="utf-8"))
sources = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
source_url = {item["id"]: item["url"] for item in sources["nationalLists"]}

aliases = {c["name"] for c in companies} | {c.get("shortName", "") for c in companies if c.get("shortName")}


def alias_conflict(name):
    return name in aliases or any(len(name) >= 2 and (name in full or full in name) for full in aliases)


def make_event_dates():
    return date.today().isoformat()


def ownership_detail(value):
    return {"state": "央国企", "private": "私企", "foreign": "外企"}.get(value, "其他")


# 1. Remove 186 official-home entries that are state/private; keep the 14 foreign ones.
foreign_names = {
    "雀巢", "麦当劳", "肯德基", "奔驰", "日产", "通用电气", "佳能",
    "尼康", "富士胶片", "三菱", "尤妮佳", "辉瑞", "礼来", "阳狮",
}
remove_names = {
    c["name"] for c in companies
    if c.get("linkType") == "official_home"
    and c["ownership"] in {"state", "private"}
    and c["name"] not in foreign_names
}
companies = [c for c in companies if c["name"] not in remove_names]

# 2. Add the compatible direct-link alternates (national-list companies).
alt = [
    c for c in expansion
    if c.get("careersUrl") and c.get("linkType") == "careers" and not alias_conflict(c["name"])
]
alt.sort(key=lambda c: c["name"])
added_alt = 0
for source in alt:
    if source["name"] in {c["name"] for c in companies}:
        continue
    companies.append({
        "id": "",
        "name": source["name"],
        "shortName": source.get("shortName") or source.get("brandKey") or source["name"],
        "ownership": source["ownership"],
        "ownershipDetail": ownership_detail(source["ownership"]),
        "industry": source.get("industry") or "other",
        "sourceLists": source.get("sourceLists", []),
        "sourceUrl": source.get("sourceUrl") or source_url.get((source.get("sourceLists") or [""])[0], ""),
        "officialUrl": source.get("officialUrl", ""),
        "careersUrl": source["careersUrl"],
        "linkType": "careers",
        "intern": source.get("intern"),
        "autumn": source.get("autumn"),
        "status": "linked",
        "lastVerifiedAt": None,
        "importSource": "expansion_candidate",
        "sourceRank": None,
    })
    added_alt += 1
    if added_alt >= 46:
        break

# 3. Add direct-link companies from job_radar; source is explicitly marked.
for source in radar:
    if source["name"] in {c["name"] for c in companies}:
        continue
    companies.append({
        "id": "",
        "name": source["name"],
        "shortName": source.get("shortName") or source["name"],
        "ownership": "private",
        "ownershipDetail": "私企",
        "industry": source.get("industry") or "other",
        "sourceLists": ["job_radar"],
        "sourceUrl": source.get("sourceUrl", ""),
        "officialUrl": source.get("officialUrl", ""),
        "careersUrl": source["careersUrl"],
        "linkType": "careers",
        "intern": source.get("intern"),
        "autumn": source.get("autumn"),
        "status": "linked",
        "lastVerifiedAt": None,
        "importSource": "job_radar",
        "sourceRank": None,
    })

# 4. Convert the 14 foreign official-home links to global careers pages.
foreign_direct = {
    "雀巢": "https://www.nestle.com/careers",
    "麦当劳": "https://careers.mcdonalds.com/",
    "肯德基": "https://careers.yum.com/",
    "奔驰": "https://careers.mercedes-benz.com/",
    "日产": "https://careers.nissan.com/",
    "通用电气": "https://jobs.gecareers.com/",
    "佳能": "https://careers.canon.com/",
    "尼康": "https://www.nikon.com/company/careers/",
    "富士胶片": "https://www.fujifilm.com/global/en/careers",
    "三菱": "https://www.mitsubishicorp.com/jp/en/careers/",
    "尤妮佳": "https://www.unicharm.com/careers/",
    "辉瑞": "https://www.pfizer.com/careers",
    "礼来": "https://careers.lilly.com/",
    "阳狮": "https://www.publicisgroupe.com/en/careers",
}
for company in companies:
    if company["name"] in foreign_direct:
        company["careersUrl"] = foreign_direct[company["name"]]
        company["linkType"] = "careers"
        company["status"] = "linked"
        company["importSource"] = "manual_foreign_direct"

# 5. Reindex and finalize.
companies = companies[:500]
for index, company in enumerate(companies, start=1):
    company["id"] = f"c{index:03d}"
    company["order"] = index
    if not company.get("shortName"):
        company["shortName"] = company["name"]

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("total", len(companies))
print("ownership", Counter(c["ownership"] for c in companies))
print("linkType", Counter(c.get("linkType") for c in companies))
print("status", Counter(c.get("status") for c in companies))
print("sourceLists", Counter(c.get("sourceLists", ["?"])[0] for c in companies))
print("added_alt", added_alt, "radar", len(radar), "removed", len(remove_names))
