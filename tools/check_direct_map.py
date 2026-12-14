import json,requests
m={
"中国兵器装备集团有限公司":"https://www.csgc.com.cn/csgc/rlzy/rczp/A003006005Gone1.html",
"中国中化控股有限责任公司":"https://sinochem.hotjob.cn/",
"中国五矿集团有限公司":"https://www.minmetals.com.cn/jrwm/",
"中国商用飞机有限责任公司":"http://zhaopin.comac.cc/",
"国家电力投资集团有限公司":"https://www.spic.com.cn/2021/jrwm/",
"中国铁路工程集团有限公司":"https://www.crec.cn/web/rlzy65/rczp11/index.html",
"中国电气装备集团有限公司":"https://www.cee-group.cn/xxgk/jrwm.htm",
"中国民生银行股份有限公司":"http://career.cmbc.com.cn:8080/index.jsp#/app/home",
"中国一重集团有限公司":"https://www.cfhi.com/yizhonggroup/rlzy/rczp/index.shtml",
"中国节能环保集团有限公司":"https://www.cecep.cn/cecep/zyly/rczp/jngs/A008014003001Gone1.html",
"良品铺子股份有限公司":"http://lppz.zhiye.com/",
"北京快手科技有限公司":"https://zhaopin.kuaishou.cn/",
"深圳前海微众银行股份有限公司":"https://hr.webank.com/",
"郑州宇通客车股份有限公司":"https://www.yutong.com/join/",
"特斯拉":"https://www.tesla.com/careers",
"麦肯锡":"https://www.mckinsey.com/careers",
"中国工商银行股份有限公司":"https://job.icbc.com.cn/",
"中国邮政集团有限公司":"https://job.chinapost.com.cn/"}
for n,u in m.items():
    try:
        r=requests.get(u,headers={'User-Agent':'Mozilla/5.0'},timeout=12,allow_redirects=True); print(r.status_code, r.url[:100], '|', n)
    except Exception as e: print('ERR',n,str(e)[:60])
