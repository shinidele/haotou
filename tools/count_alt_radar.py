import json, sqlite3
p=json.load(open('data/raw/pool_v2_matched.json',encoding='utf-8'))
c=json.load(open('data/companies.json',encoding='utf-8'))
have={x['name'] for x in c}
alt=[x for x in p if x['name'] not in have]
con=sqlite3.connect('data/raw/calendar.db'); con.row_factory=sqlite3.Row
rows=list(con.execute('select company,apply_url,source_url,jd_url from entry'))
by={}
for r in rows:
    if r['company']: by.setdefault(r['company'].strip(),[]).append(r)
count=0; samples=[]
for x in alt:
    keys=[x['name'],x.get('brandKey','')]
    hits=[]
    for k in keys:
        if not k: continue
        for comp,rs in by.items():
            if comp==k or (len(k)>=3 and (k in comp or comp in k)):
                hits+=rs
    urls=[r['apply_url'] or r['source_url'] or r['jd_url'] for r in hits if (r['apply_url'] or r['source_url'] or r['jd_url'])]
    if urls:
        count+=1; samples.append((x['name'],x['ownership'],urls[0]))
print('alt',len(alt),'with radar',count)
for s in samples[:30]: print(s)
