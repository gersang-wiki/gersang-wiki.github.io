"""Untradable items whose item-table facility recipe is a copy of another item's template
(for example 三寅劍(火): the 草薙劍 recipe, 作業量 125000). The game's acquisition list
(KR client) has no production-facility entry for them, so the recipe is dropped."""
import json, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'data.json'
IDS = ['gi8796', 'gi8797', 'gi8798', 'gi8799', 'gi8800', 'gi8801', 'gi5059', 'gi5061', 'gi7755', 'gi7756', 'gi7765',
       'gi7766', 'gi7767', 'gi7768', 'gi7803', 'gi3025', 'gi3026', 'gi3027', 'gi3028', 'gi3030', 'gi3031', 'gi3038', 'gi3039']
d = json.load(open(p, encoding='utf-8')); n = 0
for k in IDS:
    v = d['items'].get(k)
    if v and str(v.get('note', '')).startswith('生產設施製作'):
        v.pop('recipe', None); v.pop('note', None); n += 1
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('removed fake facility recipes', n)
