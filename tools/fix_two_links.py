import json
p='data/companies.json'
c=json.load(open(p,encoding='utf-8'))
m={'富士胶片':'https://careers.fujifilm.com/','阳狮':'https://careers.publicisgroupe.com/'}
for x in c:
    for k,u in m.items():
        if k in x['name']:
            x['careersUrl']=u; x['linkType']='careers'; x['status']='linked'; x['lastCheckStatus']=None; x['lastCheckedAt']=None; x['lastVerifiedAt']=None
            print(x['name'],u)
json.dump(c,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
