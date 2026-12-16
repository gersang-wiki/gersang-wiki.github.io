"""Remove template production recipes from mall/cash items ([M] items, 付費道具, event 30000-clay template).
The client item table gives every item a default production block; for these items it is not a real recipe."""
import json,re,sys
sys.path.insert(0,'/tmp')
d=json.load(open('data.json'));I=d['items']
import collections
ACQ=collections.defaultdict(set)
try:
    s=open('/tmp/gcs/00899.bin','rb').read().decode('cp949','ignore')
    for l in s.split('\n'):
        c=l.rstrip('\r').split('\t')
        if len(c)>8 and c[4].isdigit(): ACQ['gi'+c[4]].add(c[8])
except FileNotFoundError: pass
n=0
for k,v in I.items():
    if '生產設施' in v.get('note','') and v.get('recipe') and not v.get('fac') and not v.get('by') and not any('생산시설' in x for x in ACQ.get(k,[])):
        tpl=any(str(r.get('q'))=='30000' for r in v['recipe'])
        if v['cat']=='付費道具' or v['ko'].startswith('[M]') or tpl:
            v.pop('recipe');v['note']=re.sub(r'^生產設施製作(（作業量 [\d,]+）)?\n?','',v['note']).strip()
            if not v['note']: v.pop('note')
            n+=1
json.dump(d,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
print('removed',n)
