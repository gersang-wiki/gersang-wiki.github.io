"""Add skills a merc has in the client but the site missed (passive / automatic ones with no battle-menu button).
Uses KR client Lua: SetCharacterAttribute (00677), SetAttributeInfo (00675), BATTLE_MENU_ITEM numbers (00681) and the
character table (00673) to map client KIND -> merc code. Run after extracting /tmp/charatb.json.
usage: python3 tools/merc_passive_fill.py [--apply]"""
import json,re,collections,sys
C=json.load(open('/tmp/charatb.json'));d=json.load(open('data.json'));S=d['skills'];M=d['mercs']
GEN={'ATTACK','PATIENT','ATTACKAIR','MOVE','STOP','HOLD'}
def skill_of(atb):
    inf=C['INFO'].get(atb)
    if not inf: return None
    menu,order=inf; o=order.split('ORDER_')[-1]
    if o in GEN: return None
    if menu!='0' and menu in C['MENU']:
        k='gs%d'%C['MENU'][menu]
        return k if k in S else None
    for p in ('gsh','gsm'):
        k=p+o.lower()
        if k in S: return k
    return None
C2K=collections.defaultdict(list)
for k,cs in C['K2C'].items():
    for c in cs or []: C2K[c].append(k)
res=[];stat=collections.Counter()
for mid,e in M.items():
    code=mid[2:]; Ks=C2K.get(code,[])
    if not Ks: stat['nokind']+=1;continue
    sk=[x for x in e.get('sk') or [] if x in S]
    good=[k for k in Ks if set(sk)<=set(filter(None,(skill_of(a) for a in C['ATT'].get(k,[]))))]
    if not good: stat['skmismatch']+=1;continue
    if len(good)>1: stat['multi']+=1
    K=good[0];L=[skill_of(a) for a in C['ATT'].get(K,[])];L=[x for x in L if x]
    extra=[x for x in dict.fromkeys(L) if x not in sk]
    if extra:
        res.append((mid,e['zh'],K,[(x,S[x]['zh']) for x in extra]))
        if '--apply' in sys.argv: e['sk']=list(e.get('sk') or [])+extra
    stat['ok']+=1
print(stat,len(res))
for r in res: print(r)
if '--apply' in sys.argv: json.dump(d,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
