import json, sqlite3, re
from pathlib import Path
DATA=Path('data')
companies=json.loads((DATA/'companies.json').read_text(encoding='utf-8'))
home=[c for c in companies if c.get('linkType')=='official_home']
con=sqlite3.connect(DATA/'raw'/'calendar.db')
con.row_factory=sqlite3.Row
entries=list(con.execute('select company,apply_url,source_url,jd_url,source_name,project_type,notes from entry'))
by={}
for e in entries:
    by.setdefault((e['company'] or '').strip(), []).append(e)
matched=[]
for c in home:
    keys={c['name'], c.get('shortName') or '', c['name'].replace('有限公司','').replace('股份有限公司','')}
    hits=[]
    for k in keys:
        if not k: continue
        for comp, es in by.items():
            if comp == k or (len(k)>=3 and (k in comp or comp in k)):
                hits.extend(es)
    # dedupe urls
    urls=[]
    for e in hits:
        u=e['apply_url'] or e['source_url'] or e['jd_url']
        if u and u not in urls: urls.append(u)
    if urls:
        matched.append((c['name'], c['ownership'], urls[:3]))
print('home',len(home),'matched',len(matched))
for x in matched[:40]: print(x)
