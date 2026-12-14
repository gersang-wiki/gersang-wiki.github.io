"""Cash-shop items (description says 於官網巨商商店販賣, or the Korean name says 유료) get their own 付費道具 category.
The sub-category says what the item is, so 付費道具 › 翅膀, 付費道具 › 頭盔 and so on.
Summon charms stay in 護符. Run after cat_fixes.py."""
import json, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'data.json'
d = json.load(open(p, encoding='utf-8')); I = d['items']
FIX = {'gi3798': '證書・權限'}  # 物品保管牌
n = 0
for k, v in I.items():
    paid = '巨商商店' in (v.get('desc') or '') or '유료' in (v.get('ko') or '') or '(付費)' in v['zh']
    if not paid or v.get('cat') in ('付費道具', '護符', '其他'):
        continue
    c, s = v.get('cat'), v.get('sub')
    if k in FIX: sub = FIX[k]
    elif '翅膀' in v['zh']: sub = '翅膀'
    elif v['zh'].endswith('色蛋'): sub = '精靈蛋'
    elif v['zh'].endswith('煙火'): sub = '煙火'
    elif c in ('頭盔', '鞋子', '手套', '腰帶', '戒指'): sub = c
    elif c == '盔甲': sub = '衣服'
    elif c == '武器': sub = s or '武器'
    elif c == '材料': sub = '材料'
    else: sub = s or c
    v['cat'], v['sub'] = '付費道具', sub; n += 1
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('paid items', n)
