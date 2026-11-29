# 用遊戲任務書嘅官方分類（大分類／中分類／小分類次序）標記每個任務
import json
exec(open('/home/claude/tools/mercs.py').read().split('S=lambda')[0])
Z=texts('/home/claude/gts_tw/OnlineText.dat');E=texts('/home/claude/gts_ko/OnlineText.dat')
P='/home/claude/gersang-wiki/data.json';D=json.load(open(P));Q=D['quests']
def load(p):
    L=open(p,'rb').read().decode('cp949','replace').split('\n');return {l.split('\t')[0]:l.split('\t') for l in L if l and l[0].isdigit()}
R=load('/home/claude/gs/Online/Quest/quest.txt');R.update(load('/home/claude/gs_tw/Online/Quest/quest.txt'))
C={}
for k,q in Q.items():
    r=R.get(k[2:])
    if not r: q.pop('cg',None);continue
    r=r+['0']*80;I=lambda i:int(r[i]) if r[i].strip().lstrip('-').isdigit() else 0
    a,an,b,bn,cn=I(64),I(63),I(66),I(65),I(67)
    q['cg']=[a,an,b,bn,cn]
    for g in (a,b):
        if g and g not in C: C[g]={'zh':Z.get(g) or E.get(g) or '','en':E.get(g) or ''}
D['qcat']={str(k):v for k,v in C.items()}
json.dump(D,open(P,'w'),ensure_ascii=False,separators=(',',':'))
print(sum(1 for q in Q.values() if q.get('cg')),'quests;',len(C),'categories')
