import json, sqlite3
p=json.load(open('data/raw/private_top500.json',encoding='utf-8'))
print(type(p), len(p), p[0] if p else None)
