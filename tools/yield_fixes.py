# 一次合成出多個嘅道具：喺 note 加「（每次 N 個）」，成本計算會除返
import json,re
P='/home/claude/gersang-wiki/data.json';D=json.load(open(P))
Y={'gi6346':10}  # 屬性粉末
for k,n in Y.items():
    e=D['items'][k];note=re.sub(r'（每次\s*\d+\s*個）','',e.get('note') or '')
    e['note']=note+f'（每次 {n} 個）'
json.dump(D,open(P,'w'),ensure_ascii=False,separators=(',',':'))
print('ok')
