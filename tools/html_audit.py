import re,glob
for f in ['index.html','privacy.html','sources.html','404.html']:
    s=open(f,encoding='utf-8').read()
    ids=re.findall(r'\bid="([^"]+)"',s)
    dup=sorted({x for x in ids if ids.count(x)>1})
    h1=len(re.findall(r'<h1\b',s))
    blank=len(re.findall(r'<a\b(?=[^>]*target="_blank")(?![^>]*\brel=)[^>]*>',s))
    img=len(re.findall(r'<img\b',s))
    print(f,'h1',h1,'dup_ids',dup,'blank_no_rel',blank,'img',img,'og_image',bool(re.search(r'og:image',s)))
