"""Compare site data.json with decoded game tables (gersang.gcs entries in /tmp/gcs).
Run after every data update:  python3 tools/audit_game.py /tmp/gcs
Checks: NPC/direct production table (00897), India village table (00904), 百濟 + 張果老 crafts."""
import json,sys,re,collections
G=sys.argv[1] if len(sys.argv)>1 else '/tmp/gcs'
d=json.load(open('data.json',encoding='utf-8'));I=d['items'];Y=d['sys2'];N=d['npcs']
nm=lambda i:(I.get(i) or {}).get('zh',i)
txt=lambda f:open(f'{G}/{f}.bin','rb').read().decode('cp949','replace')
def q(x):
    try:return int(float(x.get('q',1)))
    except:return None
errs=[]
# production table
P={}
for l in txt('00897').splitlines():
    r=l.split('\t')
    if not(r and r[0].isdigit() and len(r)>12):continue
    ms=sorted(('gi'+r[k],int(r[k+2])) for k in range(12,len(r)-2,4) if r[k].strip() not in('','0'))
    P.setdefault('gi'+r[2],[]).append((int(r[4]),None if r[5]=='-1' else 'gn'+r[5],int(r[11] or 0),ms))
for o,V in P.items():
    e=I.get(o)
    if not e: errs.append(('production','item missing',o));continue
    r=sorted((x['i'],q(x)) for x in e.get('recipe') or [] if 'i' in x)
    ex=[(m[0],sorted((a,int(b)) for a,b in m[1])) for n in N.values() for m in n.get('ex',[]) or [] if m[0]==o]
    ok=any(r==v[3] or [x for x in r if nm(x[0])!='一億銀票']==[x for x in v[3] if nm(x[0])!='一億銀票'] for v in V) or any(m==v[3] for _,m in ex for v in V)
    if not ok: errs.append(('production','recipe',nm(o),[(nm(a),b) for a,b in r],[(nm(a),b) for a,b in V[0][3]]))
    y=re.search(r'每次\s*(\d+)\s*個',e.get('note',''))
    if e.get('by') and (int(y.group(1)) if y else 1)!=V[0][0]: errs.append(('production','yield',nm(o),V[0][0]))
# village table
V={}
for l in txt('00904').splitlines():
    r=l.split('\t')
    if len(r)>=26 and r[0].isdigit():
        V['gi'+r[4]]=(int(r[6]),sorted(('gi'+r[k+1],int(r[k+2])) for k in range(7,22,3) if r[k] not in('','0')),int(r[22]),int(r[23]),int(r[25]))
M={o:(n,sorted((a,int(b)) for a,b in ms)) for o,n,ms,t,town in Y['manu']}
for o,(n,ms,fee,days,fr) in V.items():
    e=I.get(o)
    if not e: errs.append(('village','item missing',o));continue
    if M.get(o)!=(n,ms): errs.append(('village','manu',nm(o),M.get(o),(n,ms)))
    v=e.get('vil') or {}
    if (int(v.get('fee',-1)),int(v.get('days',-1)),int(v.get('fr',-1)))!=(fee,days,fr): errs.append(('village','fee/days/friendship',nm(o),v,(fee,days,fr)))
    y=re.search(r'每次\s*(\d+)\s*個',e.get('note',''))
    if (int(y.group(1)) if y else 1)!=n: errs.append(('village','yield',nm(o),n))
# 百濟 / 張果老 vs production
for k,rows in (('baekje',Y.get('baekje',[])),('formCraft',[(f[0],f[1]) for f in Y.get('formCraft',[])])):
    for o,ms in rows:
        m=sorted((a,int(b)) for a,b in ms)
        if o in P and not any(m==[x for x in v[3] if nm(x[0])!='一億銀票'] or m==v[3] for v in P[o]):
            errs.append((k,'recipe',nm(o),[(nm(a),b) for a,b in m],[(nm(a),b) for a,b in P[o][0][3]]))

# monster drops (00673 slot table: id,name,rate/1000 % from column 32) + monster encyclopedia (00696)
Mo=d['monsters'];DT={};EN={}
for l in txt('00673').splitlines():
    r=l.split('\t')
    if len(r)>=62 and not l.startswith((';','#','$')): DT['gm'+r[0]]={'gi'+r[k]:int(r[k+2]) for k in range(32,62,3) if r[k] not in('0','') and r[k+2].isdigit()}
for l in txt('00696').splitlines():
    r=l.split('\t')
    if len(r)>29 and r[0].isdigit(): EN.setdefault('gm'+r[2],set()).update('gi'+x for x in r[19:29] if x not in('0',''))
pct=lambda v:f'{v/1000:.4f}'.rstrip('0').rstrip('.')+'%'
for mid,m in Mo.items():
    g=DT.get(mid,{});have={x['i'] for x in m.get('drops',[])}
    for x in m.get('drops',[]):
        if x['i'] in g:
            if g[x['i']]>0 and x.get('p')!=pct(g[x['i']]): errs.append(('drops','rate',m['zh'],nm(x['i']),x.get('p'),pct(g[x['i']])))
        elif x['i'] not in EN.get(mid,set()): errs.append(('drops','not in game',m['zh'],nm(x['i'])))
    for i,v in g.items():
        if i not in have: errs.append(('drops','missing on site',m['zh'],nm(i),pct(v)))
for e in errs: print(*e)
print(f'{len(errs)} mismatches ({len(P)} production, {len(V)} village rows checked)')
