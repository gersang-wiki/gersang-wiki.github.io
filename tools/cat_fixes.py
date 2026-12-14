"""Sort items by what they are, not by where they come from.
1) Items filed under a source category (付費道具 = cash shop, 製作 = crafting NPC,
   其他・友好度商店) move to the functional category of their same-name twin.
2) Untradable/event copies of food and consumables follow their tradable twin.
3) Leftovers without a twin get an explicit category below.
Crafting NPC, recipe and shop source stay on each item page."""
import json, re, collections, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'data.json'
d = json.load(open(p, encoding='utf-8')); I = d['items']
SRC = {'付費道具', '製作', '其他'}; NOT = SRC | {'匠人技術', '護符'}
KEEP_OTHER = {  # old trade goods -> 貿易品
    'gi279', 'gi609', 'gi65', 'gi64', 'gi57', 'gi69', 'gi63', 'gi336', 'gi68', 'gi67', 'gi56', 'gi66'}
def base(z):
    z = re.sub(r'^(\s*\[[^\]]*\])+', '', z)
    return re.sub(r'\(\s*不可交易\s*\)|-?\s*不可交易|綁定|\(\d+日\)|-\d+日|\s+', '', z)
ut = lambda v: bool(re.search('不可交易|綁定', v['zh']))
G = collections.defaultdict(list)
for k, v in I.items(): G[base(v['zh'])].append(k)
moves = {}
for b, ks in G.items():
    if len({I[k].get('cat') for k in ks}) < 2: continue
    cand = [k for k in ks if I[k].get('cat') not in NOT]
    if not cand: continue
    tr = [k for k in cand if not ut(I[k])] or cand
    tgt = collections.Counter((I[k]['cat'], I[k].get('sub')) for k in tr).most_common(1)[0][0]
    for k in ks:
        v = I[k]; c = v.get('cat')
        if c == tgt[0] or k in KEEP_OTHER: continue
        if c in SRC or (ut(v) and c in ('材料', '消耗品') and tgt[0] in ('使用道具', '消耗品')):
            moves[k] = tgt
RULES = [  # (regex on zh, current cat, target)
    (r'死神印章|寺院書板|石板|^閃亮的|^薄金板$|^金冠飾品$|^鐵製劍', '製作', ('材料', '一般材料')),
    (r'陣$|陣法$', '製作', ('消耗品', '陣法')),
    (r'掃蕩令', '製作', ('消耗品', '增益・經驗')),
    (r'怪物證書', '製作', ('材料', '生物')),
    (r'^登巴$', '製作', ('使用道具', '酒')),
    (r'^解封符', None, ('消耗品', '其他消耗品')),
    (r'印章$|許可書|名簿', '付費道具', ('消耗品', '證書・權限')),
    (r'^武器教材', '付費道具', ('消耗品', '轉職・升級材料')),
    (r'箱子$', '付費道具', ('消耗品', '寶箱・禮包')),
    (r'^傳送符', '其他', ('消耗品', '傳送符')),
    (r'^麻花糖捲$', '其他', ('使用道具', '食物')),
]
for k, v in I.items():
    if k in moves or k in KEEP_OTHER: continue
    for rx, cat, tgt in RULES:
        if re.search(rx, v['zh']) and (cat is None or v.get('cat') == cat) and v.get('cat') in SRC:
            moves[k] = tgt; break
for k in KEEP_OTHER:
    if I[k].get('cat') == '其他': moves[k] = ('貿易品', '貿易品')
n = 0
for k, (c, s) in moves.items():
    if (I[k].get('cat'), I[k].get('sub')) != (c, s):
        I[k]['cat'], I[k]['sub'] = c, s; n += 1
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
left = collections.Counter((v['cat'], v.get('sub')) for v in I.values() if v.get('cat') in SRC)
print('moved', n, 'left in source cats', dict(left))
