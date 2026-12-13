import json
from datetime import date
from pathlib import Path

DATA = Path("data")
companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
today = date.today().isoformat()

fixes = {
    "重庆市博赛矿业(集团)有限公司": "https://www.cqbosai.com/",
    "山东太阳控股集团有限公司": "https://www.sunpapergroup.com/",
    "浙江中成控股集团有限公司": "http://www.zjzhongcheng.com/",
    "山西晋南钢铁集团有限公司": "http://www.lihengsteel.com/",
    "湖南五江控股集团有限公司": "http://www.wujogroup.com/",
    "海澜集团有限公司": "http://www.heilan.com.cn/",
    "中国民航信息集团有限公司": "https://www.travelsky.cn/",
    "济源市万洋冶炼(集团)有限公司": "https://www.wanyanggroup.cn/",
    "安徽天大企业(集团)有限公司": "http://www.tianda-group.com/",
    "上海均瑶(集团)有限公司": "https://www.juneyao.com/",
    "沙师弟(重庆)网络科技有限公司": "https://www.shabro.cn/",
    "江苏沙钢集团有限公司": "https://www.shaganggf.com/",
    "河北文安钢铁集团有限公司": "http://www.wenanjituan.com/",
}
review_only = {"沙师弟(重庆)网络科技有限公司"}

count = 0
for company in companies:
    url = fixes.get(company["name"])
    if not url:
        continue
    company["careersUrl"] = url
    company["officialUrl"] = url
    company["linkType"] = "official_home"
    if company["name"] in review_only:
        company["status"] = "review"
        company["reviewNote"] = "官网 502，保留待复核"
    else:
        company["status"] = "verified"
        company["lastVerifiedAt"] = today
    count += 1

DATA.joinpath("companies.json").write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print("updated", count)
print("verified", sum(1 for c in companies if c.get("status") == "verified"))
print("review", sum(1 for c in companies if c.get("status") == "review"))
