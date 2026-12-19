"""Stamp the same build id into index.html (BUILD) and data.json (build).
A browser holding a cached index.html that does not match the fresh data.json reloads itself once with ?b=<build>.
Run before each publish that changes index.html or the data layout."""
import json, re, time
B = time.strftime('%Y%m%d%H%M')
s = open('index.html', encoding='utf-8').read()
s = re.sub(r"BUILD='\d+'", f"BUILD='{B}'", s, count=1)
open('index.html', 'w', encoding='utf-8').write(s)
d = json.load(open('data.json', encoding='utf-8')); d['build'] = B
json.dump(d, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(B)
