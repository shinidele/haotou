import json, requests
from concurrent.futures import ThreadPoolExecutor, as_completed
c=json.load(open('data/companies.json',encoding='utf-8'))
xs=[x for x in c if x.get('status')=='linked']
def chk(x):
    u=x.get('careersUrl','')
    try:
        r=requests.get(u,headers={'User-Agent':'Mozilla/5.0'},timeout=10,allow_redirects=True)
        return x['name'],u,r.status_code
    except Exception as e:
        return x['name'],u,-1
res=[]
with ThreadPoolExecutor(max_workers=10) as ex:
    futs=[ex.submit(chk,x) for x in xs]
    for f in as_completed(futs): res.append(f.result())
print('checked',len(res))
from collections import Counter
print('status',Counter(s for _,_,s in res))
bad=[(n,u,s) for n,u,s in res if s in (404,410,500,502,503,504)]
print('hard_fail',len(bad))
for n,u,s in bad[:25]: print(s,n,u)
