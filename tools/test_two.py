import requests
for u in ['https://careers.fujifilm.com/','https://careers.publicisgroupe.com/']:
    try:
        r=requests.get(u,headers={'User-Agent':'Mozilla/5.0'},timeout=15,allow_redirects=True); print(u,r.status_code,r.url)
    except Exception as e: print(u,'ERR',str(e)[:80])
