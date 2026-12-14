import requests
urls={
'东风1':'https://www.dfmc.com.cn/zhaopin/rencaizhaopin.html',
'东风2':'http://dfmc.hotjob.cn',
'东风3':'https://dfmc.hotjob.cn/',
'尼康1':'https://job.axol.jp/qd/c/nikon/job/list',
'尼康2':'https://www.jp.nikon.com/company/recruitment/career/recruit/requirements.html',
'尼康3':'https://www.nikonusa.com/content/careers',
}
for n,u in urls.items():
    try:
        r=requests.get(u,headers={'User-Agent':'Mozilla/5.0'},timeout=12,allow_redirects=True); print(n,r.status_code,r.url[:120])
    except Exception as e: print(n,'ERR',str(e)[:100])
