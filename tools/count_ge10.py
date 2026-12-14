import json,sqlite3,collections
c=json.load(open('data/companies.json',encoding='utf-8'))
con=sqlite3.connect('data/raw/calendar.db'); con.row_factory=sqlite3.Row
rows=list(con.execute('select company,count(*) n from entry group by company'))
by={r['company']:r['n'] for r in rows}
print('cur_all',len(c),'cur_job_radar',sum(1 for x in c if (x.get('sourceLists') or [''])[0]=='job_radar'))
for t in [10,8,5,3,1]:
    print('cur_ge',t,sum(1 for x in c if by.get(x['name'],0)>=t))
print('all_companies_with_ge10',sum(1 for n in by.values() if n>=10))
print('all_companies_with_ge5',sum(1 for n in by.values() if n>=5))
print('top',sorted(((n,cnt) for n,cnt in by.items()),key=lambda x:-x[1])[:30])
print('cur_lt10_with_counts',sum(1 for x in c if 0<by.get(x['name'],0)<10),'no_match',sum(1 for x in c if by.get(x['name'],0)==0))
