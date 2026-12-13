import json
import re
import sys
from collections import Counter
from pathlib import Path

DATA = Path("data")
filename = sys.argv[1] if len(sys.argv) > 1 else "companies.json"
companies = json.loads((DATA / filename).read_text(encoding="utf-8"))

RULES = [
    ("defense", r"核工业|航天|航空工业|航空发动机|兵器|船舶|军工|航发|雷达|导弹|商用飞机|航材|航信"),
    ("finance", r"银行|保险|证券|基金|金融|资本|信托|期货|资产管理|投资|国新|诚通|光大"),
    ("health", r"医药|药业|医疗|生物|健康|制药|医院|医疗器械|药明|迈瑞|辉瑞|强生|罗氏|诺华|阿斯利康|默克|拜耳|赛诺菲|葛兰素|礼来|诺和诺德"),
    ("auto", r"汽车|整车|新能源车|电动车|出行|轮胎|宝马|奔驰|大众|丰田|本田|日产|福特|通用汽车|特斯拉"),
    ("energy", r"石油|石化|海油|化工|能源|电力|电网|煤炭|煤业|核能|燃气|新能源|光伏|风电|储能|铝业|稀土|有色|黄金|矿冶|五矿|宝武|鞍钢|中铝|中煤|中化|化学工程|盐业"),
    ("electronics", r"电子|半导体|芯片|通信|光电|显示|集成电路|电子信息|电科|联通|电信|移动|卫星网络|数据集团|航信"),
    ("internet", r"互联网|网络|软件|电子商务|平台|京东|阿里|腾讯|百度|美团|字节|快手|小红书|滴滴|拼多多|网易|小米|华为|联想|360|携程|去哪儿|哔哩哔哩"),
    ("agriculture", r"农业|食品|牧|乳业|粮油|饲料|养殖|酒业|饮料|中粮|储备粮|林业|农发|双汇|伊利|蒙牛|农夫山泉|牧原|新希望|温氏|海大|圣农"),
    ("culture", r"文化|传媒|影视|娱乐|游戏|动漫|广告|出版|演艺|旅游|酒店|教育|华侨城|保利|宋城|华强方特|芒果|光线|华策|阅文|中文在线|掌阅|蓝色光标|完美世界|米哈游|哔哩哔哩|喜马拉雅"),
    ("logistics", r"物流|供应链|快递|航运|港口|运输|仓储|远洋|海运|招商局|顺丰|京东物流|菜鸟|中通|圆通|韵达|申通|极兔|DHL|DSV"),
    ("construction", r"建筑|建设|地产|置业|工程|基建|水泥|建材|铁路|中铁|铁建|交建|电建|能建|中建|葛洲坝|万科|龙湖|新城控股"),
    ("consulting", r"咨询|会计|律师|审计|设计院|研究院|麦肯锡|波士顿|贝恩|埃森哲|德勤|普华永道|安永|毕马威|奥美|WPP|阳狮|电通"),
    ("education", r"教育|学校|培训|新东方|好未来"),
    ("public", r"环保|环境|水务|公用|园林|博世科|光大环境"),
    ("consumer", r"消费|零售|商业|超市|电商|贸易|商贸|服装|服饰|鞋|皮革|美妆|日化|家居|家具|食品|酒|饮料|茶|糖|肉|水产|纺织|安踏|李宁|耐克|阿迪达斯|宝洁|联合利华|欧莱雅|玛氏|雀巢|可口可乐|百事|星巴克|麦当劳|肯德基|宜家|美的|格力|TCL|海尔"),
    ("manufacturing", r"钢铁|钢|冶炼|金属|铜|锌|锰|镍|钨|钼|矿业|焦化|化纤|印染|纸业|包装|玻璃|陶瓷|木业|橡胶|塑料|电缆|电气|机械|重工|装备|制造|工业|材料|新材料|电池|轴承|阀门|泵|机床|水泥"),
]

MANUAL = {
    "国家电网有限公司": "energy",
    "中国南方电网有限责任公司": "energy",
    "中国华能集团有限公司": "energy",
    "中国大唐集团有限公司": "energy",
    "中国华电集团有限公司": "energy",
    "国家电力投资集团有限公司": "energy",
    "中国长江三峡集团有限公司": "energy",
    "国家能源投资集团有限责任公司": "energy",
    "中国电信集团有限公司": "electronics",
    "中国联合网络通信集团有限公司": "electronics",
    "中国移动通信集团有限公司": "electronics",
    "中国卫星网络集团有限公司": "electronics",
    "国家数据集团有限公司": "internet",
    "中国第一汽车集团有限公司": "auto",
    "东风汽车集团有限公司": "auto",
    "中国长安汽车集团有限公司": "auto",
    "中国建筑集团有限公司": "construction",
    "中国铁路工程集团有限公司": "construction",
    "中国铁道建筑集团有限公司": "construction",
    "中国交通建设集团有限公司": "construction",
    "中国电力建设集团有限公司": "construction",
    "中国能源建设集团有限公司": "construction",
    "中国建材集团有限公司": "manufacturing",
    "中国中车集团有限公司": "manufacturing",
    "中国一重集团有限公司": "manufacturing",
    "中国机械工业集团有限公司": "manufacturing",
    "中国钢研科技集团有限公司": "manufacturing",
    "中国有研科技集团有限公司": "manufacturing",
    "中国资源循环集团有限公司": "public",
    "中国节能环保集团有限公司": "public",
    "中国国际工程咨询有限公司": "consulting",
    "中国国际技术智力合作集团有限公司": "consulting",
    "中国建筑科学研究院有限公司": "construction",
    "中国建设科技有限公司": "construction",
    "中国冶金地质总局": "manufacturing",
    "中国煤炭地质总局": "energy",
    "新兴际华集团有限公司": "manufacturing",
    "中国检验认证（集团）有限公司": "consulting",
    "中国物流集团有限公司": "logistics",
    "中国远洋海运集团有限公司": "logistics",
    "招商局集团有限公司": "logistics",
    "中国航空集团有限公司": "logistics",
    "中国东方航空集团有限公司": "logistics",
    "中国南方航空集团有限公司": "logistics",
    "中国商用飞机有限责任公司": "defense",
    "中国航空器材集团有限公司": "defense",
    "中国民航信息集团有限公司": "electronics",
    "中国旅游集团有限公司[香港中旅（集团）有限公司]": "culture",
    "华侨城集团有限公司": "culture",
    "中国保利集团有限公司": "culture",
    "中国医药集团有限公司": "health",
    "中粮集团有限公司": "agriculture",
    "中国农业发展集团有限公司": "agriculture",
    "中国林业集团有限公司": "agriculture",
    "中国储备粮管理集团有限公司": "agriculture",
    "中国盐业集团有限公司": "consumer",
    "中国中化控股有限责任公司": "energy",
    "中国化学工程集团有限公司": "energy",
    "中国石油天然气集团有限公司": "energy",
    "中国石油化工集团有限公司": "energy",
    "中国海洋石油集团有限公司": "energy",
    "国家石油天然气管网集团有限公司": "energy",
    "中国华能集团有限公司": "energy",
    "中国广核集团有限公司": "energy",
    "中国核工业集团有限公司": "defense",
    "中国航天科技集团有限公司": "defense",
    "中国航天科工集团有限公司": "defense",
    "中国航空工业集团有限公司": "defense",
    "中国船舶集团有限公司": "defense",
    "中国兵器工业集团有限公司": "defense",
    "中国兵器装备集团有限公司": "defense",
    "中国电子科技集团有限公司": "electronics",
    "中国电子信息产业集团有限公司": "electronics",
    "中国信息通信科技集团有限公司": "electronics",
    "中国铁路通信信号集团有限公司": "electronics",
}

for company in companies:
    name = company["name"]
    if name in MANUAL:
        company["industry"] = MANUAL[name]
        continue
    for industry, pattern in RULES:
        if re.search(pattern, name):
            company["industry"] = industry
            break
    if company["industry"] == "other" and company["ownership"] != "foreign":
        # 民企 500 强中大量是制造业控股集团，名称里不一定带行业词。
        company["industry"] = "manufacturing"

DATA.joinpath(filename).write_text(json.dumps(companies, ensure_ascii=False, indent=2), encoding="utf-8")
print(dict(Counter(c["industry"] for c in companies)))
