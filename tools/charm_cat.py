"""Put every summon charm (護身符, 神獸符, 天王符, 明王符) into one 護符 category.
They all summon a guardian that helps in battle, but were scattered across
付費道具・守護符, 其他・特殊 and 製作 (by crafting NPC). Crafting info stays in recipe/by."""
import json, re, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'data.json'
d = json.load(open(p, encoding='utf-8'))
n = 0
for k, v in d['items'].items():
    z = v.get('zh', '')
    if '協助戰鬥' not in (v.get('desc') or ''):
        continue
    if z.startswith('護身符'): sub = '護身符'
    elif z.startswith('神獸符'): sub = '神獸符'
    elif re.search(r'天王符', z): sub = '天王符'
    elif re.search(r'明王符', z): sub = '明王符'
    else: continue
    if v.get('cat') != '護符' or v.get('sub') != sub:
        v['cat'], v['sub'] = '護符', sub; n += 1
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('charms moved', n)
