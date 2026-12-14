import json,sqlite3,collections
c=json.load(open('data/companies.json',encoding='utf-8'))
con=sqlite3.connect('data/raw/calendar.db'); con.row_factory=sqlite3.Row
by={r['company']:r['n'] for r in con.execute('select company,count(*) n from entry group by company')}
jr=[x for x in c if (x.get('sourceLists') or [''])[0]=='job_radar']
print('job_radar current',len(jr),collections.Counter(by.get(x['name'],0) for x in jr))
for k in ['1','2','3','4']:
    xs=[x['name'] for x in jr if by.get(x['name'],0)==int(k)]
    print(k,len(xs),xs[:8])
print('current 3-4 total',sum(1 for x in c if 3<=by.get(x['name'],0)<=4))
print('current <=4 total',sum(1 for x in c if 1<=by.get(x['name'],0)<=4))
