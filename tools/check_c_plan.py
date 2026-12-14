import json
c=json.load(open('data/companies.json',encoding='utf-8'))
e=json.load(open('data/expansion_candidates.json',encoding='utf-8'))
r=json.load(open('data/radar_129.json',encoding='utf-8'))
aliases={x['name'] for x in c}|{x.get('shortName','') for x in c if x.get('shortName')}
def bad(name):
    return name in aliases or any(len(name)>=2 and (name in full or full in name) for full in aliases if full)
for own in ['state','private']:
    xs=[x for x in e if x.get('careersUrl') and x.get('ownership')==own and not bad(x['name'])]
    print(own,len(xs))
print('radar overlap alt',len({x['name'] for x in r} & {x['name'] for x in e if x.get('careersUrl')}))
print('radar bad',sum(1 for x in r if bad(x['name'])))
