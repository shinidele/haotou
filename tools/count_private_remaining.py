import json, sqlite3
p=json.load(open('data/raw/private_top500.json',encoding='utf-8'))
c=json.load(open('data/companies.json',encoding='utf-8')); have={x['name'] for x in c}
con=sqlite3.connect('data/raw/calendar.db'); con.row_factory=sqlite3.Row
rows=list(con.execute('select company,apply_url,source_url,jd_url from entry'))
by={}
for r in rows:
    if r['company']: by.setdefault(r['company'].strip(),[]).append(r)
alt=[]; count=0
for x in p:
    if x['name'] in have: continue
    keys=[x['name']]
    hits=[]
    for k in keys:
        for comp,rs in by.items():
            if comp==k or (len(k)>=3 and (k in comp or comp in k)): hits+=rs
    urls=[]
    for r in hits:
        u=r['apply_url'] or r['source_url'] or r['jd_url']
        if u and u not in urls: urls.append(u)
    if urls:
        count+=1; alt.append((x['name'],urls[0]))
print('private not in 500',len(p)-sum(1 for x in p if x['name'] in have),'with radar',count)
for s in alt[:30]: print(s)
