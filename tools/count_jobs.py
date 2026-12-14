import json,sqlite3,collections
c=json.load(open('data/companies.json',encoding='utf-8'))
con=sqlite3.connect('data/raw/calendar.db'); con.row_factory=sqlite3.Row
rows=list(con.execute('select company,count(*) n from entry group by company'))
by={r['company']:r['n'] for r in rows}
vals=[by.get(x['name'],0) for x in c]
print('current 500 matches',sum(1 for v in vals if v),'no_match',sum(1 for v in vals if not v))
print('count_dist',collections.Counter(vals).most_common(15))
low=[(x['name'],by.get(x['name'],0),x['ownership'],x['sourceLists'][0] if x.get('sourceLists') else '') for x in c if 0<by.get(x['name'],0)<=4]
print('low',len(low))
for x in low[:80]: print(x)
print('--- candidates ---')
for r in sorted(rows,key=lambda r:-r['n'])[:20]: print(r['company'],r['n'])
