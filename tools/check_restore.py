import requests
for n,u in {'小米':'https://hr.xiaomi.com/','蚂蚁':'https://talent.antgroup.com/','万达':'https://wanda.hotjob.cn/','美团':'https://career.meituan.com/web/home?source=mtgw'}.items():
    try:
        r=requests.get(u,headers={'User-Agent':'Mozilla/5.0'},timeout=15,allow_redirects=True); print(n,r.status_code,r.url[:120])
    except Exception as e: print(n,'ERR',str(e)[:80])
