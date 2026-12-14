import requests
urls={
'东风':'https://dfmc.hotjob.cn/',
'大东海':'https://www.ddh.cn/employ/13.html',
'蓝色光标':'https://bluefocus.jobs.feishu.cn/campus2025',
'尼康1':'https://www.nikon.com/careers/',
'尼康2':'https://www.nikon.com/about/careers/',
'东芝':'https://www.global.toshiba/jp/recruit/corporate/newgraduates/information/base.html',
'花王':'https://www.kao-recruit.jp/',
'宜家':'https://jobs.ikea.com/'}
for n,u in urls.items():
    try:
        r=requests.get(u,headers={'User-Agent':'Mozilla/5.0'},timeout=15,allow_redirects=True); print(n,r.status_code,r.url[:120])
    except Exception as e: print(n,'ERR',str(e)[:70])
