"""Test-server items (測試用 / 測服 in the Chinese name, 테스트 in the Korean name) are not
obtainable in the live game: file them under 其他 › 測試用 so they stop mixing with real gear.
Run before paid_cat.py."""
import json, re, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'data.json'
d = json.load(open(p, encoding='utf-8')); n = 0
for k, v in d['items'].items():
    if re.search(r'測試|測服', v['zh']) or re.search(r'테스트|테섭', v.get('ko') or ''):
        if (v.get('cat'), v.get('sub')) != ('其他', '測試用'):
            v['cat'], v['sub'] = '其他', '測試用'; n += 1
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('test items', n)
