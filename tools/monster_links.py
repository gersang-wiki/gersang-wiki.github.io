# 怪物同場出現／召喚關係同真實戰鬥組合（來源：나무위키 천하제일상 거상/던전，韓服資料）
import json
P='/home/claude/gersang-wiki/data.json'
d=json.load(open(P));M=d['monsters'];C=d['combos']
SUM=[('gmM45','gmM43'),('gmD213','gmD53'),('gmD215','gmE81'),('gmD186','gmD51'),('gmD190','gmE82'),('gmD201','gmD52'),
 ('gmD202','gmE49'),('gmH48','gmH49'),('gmD223','gmD152'),('gmD227','gmD235'),('gmD251','gmD247'),('gmD177','gmD54'),
 ('gmD178','gmE83'),('gmK20','gmK22'),('gmK21','gmK23')]
SUMT=[('gmM99','졸개호랑이','嘍囉老虎'),('gmG116','박쥐떼','蝙蝠群')]+[(k,'망령의 궤','亡靈之櫃') for k in ('gmP82','gmP83','gmP84','gmP85')]
J=lambda a,b:[(x,y) for x in a for y in b]
WITH=J(['gmJ30','gmJ31','gmJ32','gmJ33'],['gmJ38','gmJ39'])+J(['gmJ108','gmJ109','gmJ110','gmJ111','gmJ116','gmJ117','gmJ118','gmJ119'],['gmJ125','gmJ124'])\
 +J(['gmI09','gmI10','gmI99','gmI100'],['gmI11'])+[('gmJ127','gmI09'),('gmJ127','gmI11'),('gmJ133','gmI10'),('gmJ133','gmI11'),('gmI34','gmI99'),('gmI34','gmI11'),('gmI40','gmI100'),('gmI40','gmI11')]\
 +J(['gmK172'],['gmK170','gmK171'])+J(['gmI11'],['gmL20','gmL19'])\
 +J(['gmK238'],['gmL57','gmL61'])+J(['gmK236'],['gmL55','gmL59'])+J(['gmK235'],['gmL54','gmL58'])+J(['gmK237'],['gmL56','gmL60'])\
 +J(['gmN38','gmN40'],['gmN29'])+[('gmD119','gmD121'),('gmH00','gmH01'),('gmE70','gmE68')]+J(['gmE69'],['gmE59','gmE116'])+J(['gmE62','gmE63'],['gmE61','gmE67','gmE71'])
WITHC=[('gmM01','gmM33'),('gmM08','gmM18')]  # 戰鬥力 1,000 以上先會一齊出
WITHT=[('gmD120','코모도 도마뱀','科莫多巨蜥')]
for v in M.values(): v.pop('mw',None)
def add(a,x):
    L=M[a].setdefault('mw',[])
    if x not in L: L.append(x)
for a,b in SUM:
    assert a in M and b in M,(a,b); add(a,['s',b]); add(b,['sb',a])
for a,ko,zh in SUMT: assert a in M; add(a,['st',zh,ko])
for a,b in WITH:
    assert a in M and b in M,(a,b); add(a,['w',b]); add(b,['w',a])
for a,b in WITHC: add(a,['wc',b]); add(b,['wc',a])
for a,ko,zh in WITHT: add(a,['wt',zh,ko])
SRC='나무위키（韓服資料）'
REAL={'gmI174':[('gmI174',9),('gmI175',1)],'gmI175':[('gmI175',9),('gmI174',1)],'gmI176':[('gmI176',4),('gmI175',3),('gmI174',3)],
 'gmE91':[('gmE91',5),('gmE89',5)],'gmE90':[('gmE90',5),('gmE91',5)],'gmE81':[('gmE81',1),('gmE91',5),('gmE90',4)]}
for lead,ms in REAL.items():
    k='cbd-'+lead
    c=C.get(k) or {'zh':M[lead]['zh']+' 組合','en':(M[lead].get('en','')+' party').strip(),'ko':M[lead]['ko']+' 조합','lead':lead,'sv':['tw','gl']}
    c['mons']=[{'i':i,'q':q} for i,q in ms];c['note']='組合資料來源：'+SRC;c['src']='w';C[k]=c
json.dump(d,open(P,'w'),ensure_ascii=False,separators=(',',':'))
print(sum(1 for v in M.values() if v.get('mw')),'monsters linked;',len(REAL),'combos')
