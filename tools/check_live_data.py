import json,re,requests
s=requests.get('https://haotou.pages.dev/assets/data.js?v=20261214-4',timeout=30).text
d=json.loads(s[s.find('{'):s.rfind('}')+1])
c=d['companies']
rx=re.compile(r'(career|job|zhaopin|talent|campus|recruit|apply|zhiye|mokahr|hotjob|feishu|iguopin|join|hr\.)',re.I)
bad=[x for x in c if re.match(r'^https?://[^/]+/?$',x.get('url') or '') and not rx.search(x['url'])]
print('total',len(c),'careers',sum(1 for x in c if x['linkType']=='careers'),'official',sum(1 for x in c if x['linkType']=='official_home'),'review',sum(1 for x in c if x['status']=='review'),'homepage_like',len(bad))
print('sources', {k:sum(1 for x in c if x['sourceLabel']==k) for k in sorted({x['sourceLabel'] for x in c})})
