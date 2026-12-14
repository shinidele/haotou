import json,re,sqlite3
c=json.load(open('data/companies.json',encoding='utf-8'))
rx=re.compile(r'(career|job|zhaopin|talent|campus|recruit|apply|zhiye|mokahr|hotjob|feishu|iguopin|join|hr\.)',re.I)
bad=[x for x in c if re.match(r'^https?://[^/]+/?$',x.get('careersUrl') or '') and not rx.search(x['careersUrl'])]
con=sqlite3.connect('data/raw/calendar.db'); con.row_factory=sqlite3.Row
rows=list(con.execute('select company,apply_url,source_url,project_type from entry'))
m={}
for r in rows:
    m.setdefault(r['company'],[]).append(r['apply_url'] or r['source_url'] or '')
print('bad',len(bad))
for x in bad:
    hits=m.get(x['name']) or []
    direct=[u for u in hits if rx.search(u)]
    print(x['name'],'|',x.get('careersUrl'),'|',direct[:2])
