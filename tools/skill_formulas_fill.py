"""Fill missing skill formulas from the Korean client pack (gersang.gcs).
The pack is a run of zlib streams; the Lua inside holds AddSkillInformation(ORDER_X, ..., "lua_fn")
and the lua_fn bodies. Skills whose key is gs/gsh/gsm + lower(X) and have no formula yet get
fbody (and f when the damage is a single expression).
usage: python3 tools/skill_formulas_fill.py path/to/gersang.gcs [data.json]"""
import json, re, sys, zlib
gcs = sys.argv[1]; p = sys.argv[2] if len(sys.argv) > 2 else 'data.json'
b = open(gcs, 'rb').read()
texts = []; i = 0
while True:
    js = [b.find(h, i) for h in (b'\x78\x01', b'\x78\x9c', b'\x78\xda', b'\x78\x5e')]
    js = [j for j in js if j >= 0]
    if not js: break
    j = min(js)
    try:
        d = zlib.decompressobj(); out = d.decompress(b[j:j + 8000000])
        if not d.eof: raise ValueError
        if b'AddSkillInformation' in out or b'function lua_' in out:
            texts.append(out.decode('cp949', 'replace').replace('\r\n', '\n'))
        i = j + (len(b[j:j + 8000000]) - len(d.unused_data))
    except Exception:
        i = j + 2
A, F = {}, {}
for s in texts:
    for m in re.finditer(r'AddSkillInformation\(\s*EnumBattleOrder\.ORDER_(\w+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,[^"]*?"(lua_\w+)"', s):
        A.setdefault(m.group(1), m.group(5))
    for m in re.finditer(r'function (lua_\w+)\s*\(([^)]*)\)\s*\n([\s\S]*?)\nend\b', s):
        F.setdefault(m.group(1), m.group(3))
def clean(body):
    L = []
    for line in body.split('\n'):
        line = re.sub(r'\s*--.*$', '', line).strip()
        if line: L.append(line)
    return '\n'.join(L)
D = json.load(open(p, encoding='utf-8')); n = 0
for k, v in D['skills'].items():
    if v.get('fbody') or v.get('f'): continue
    fn = A.get(re.sub(r'^gs[hm]?', '', k).upper())
    if not fn or fn not in F: continue
    body = clean(F[fn])
    if not body: continue
    v['fbody'] = body; n += 1
    m = re.match(r'local siDamage\s*=\s*(.+)\n(?:local [^\n]+\n)*return siDamage\b', body)
    if m and 'if ' not in body and 'siDamage' not in m.group(1):
        v['f'] = m.group(1).strip(); v['rate'] = 'siMagicApplyRate' in body
json.dump(D, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('orders', len(A), 'functions', len(F), 'filled', n)
