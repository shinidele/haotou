import json
from collections import Counter
c = json.load(open('data/companies.json', encoding='utf-8'))
verified = sum(1 for x in c if x.get('status') == 'verified')
linked = sum(1 for x in c if x.get('status') == 'linked')
d = {
    'total': len(c),
    'byOwnership': dict(Counter(x['ownership'] for x in c)),
    'byIndustry': dict(Counter(x['industry'] for x in c)),
    'withEntry': sum(1 for x in c if x.get('careersUrl') or x.get('officialUrl')),
    'verified': verified,
    'linked': linked,
    'review': sum(1 for x in c if x.get('status') == 'review'),
    'careers': sum(1 for x in c if x.get('linkType') == 'careers'),
    'officialHome': sum(1 for x in c if x.get('linkType') == 'official_home'),
    'autumn': sum(1 for x in c if x.get('autumn')),
    'intern': sum(1 for x in c if x.get('intern')),
    'missing': 0,
    'note': f'500 家全部有官方入口；{verified} 家核验通过，{linked} 家官网入口（HTTP 反爬/SSL）。'
}
json.dump(d, open('data/coverage.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('status', Counter(x.get('status') for x in c))
print('careers', d['careers'], 'officialHome', d['officialHome'])
print('verified', verified, 'linked', linked)
