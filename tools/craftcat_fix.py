"""匠人技術 should hold profession-made materials only. Move the finished goods that
ended up there (and a few other strays) to the category of what they are."""
import json, re, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'data.json'
d = json.load(open(p, encoding='utf-8')); I = d['items']
R = [  # (regex on zh, only from these cats, target)
    (r'傳送符', {'匠人技術'}, ('消耗品', '傳送符')),
    (r'變身令書|變身咒語書', {'匠人技術', '消耗品'}, ('消耗品', '變身令書')),
    (r'^小小\(', {'匠人技術'}, ('消耗品', '小小（跟寵）')),
    (r'丹藥|經驗值卷軸', {'匠人技術'}, ('消耗品', '增益・經驗')),
    (r'戰鬥票券', {'匠人技術'}, ('消耗品', '票券')),
    (r'^兵法24篇', {'匠人技術'}, ('消耗品', '轉職・升級材料')),
    (r'^不死神符', {'匠人技術'}, ('消耗品', '其他消耗品')),
    (r'箱子$|飾品盒$|道具箱$', {'匠人技術'}, ('消耗品', '寶箱・禮包')),
    (r'^[金銀]簪$', {'匠人技術'}, ('貿易品', '貿易品')),
    (r'之石像\(', {'匠人技術'}, ('材料', '怪物封印')),
    (r'^(天雷草|深淵草)', {'材料'}, ('使用道具', '藥')),
]
n = 0
for k, v in I.items():
    for rx, frm, tgt in R:
        if v.get('cat') in frm and re.search(rx, v['zh']):
            if tgt[1] == '變身令書' and v.get('cat') == '消耗品' and v.get('sub') == '變身令書': break
            if (v['cat'], v.get('sub')) != tgt: v['cat'], v['sub'] = tgt; n += 1
            break
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('moved', n)
