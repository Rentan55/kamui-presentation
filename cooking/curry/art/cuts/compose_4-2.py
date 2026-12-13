#!/usr/bin/env python3
"""4-2 材料（cut_03〜cut_05）のキーフレームと指示書を書き出す。
使い方: python3 compose_4-2.py  （cooking/curry/art/out の CU-20/21/22.png を使う。文字は CU-21 の中だけ）"""
import json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..', 'out')
COM = os.path.join(HERE, '..', '..', '..', 'common', 'out')
def load(p): return Image.open(p).convert('RGBA')
board = load(os.path.join(COM, 'C-BG-BOARD_bg.png'))
cream = Image.new('RGBA', (1920, 1080), (0xFF, 0xF8, 0xEC, 255))

def save(img, name): img.convert('RGB').save(os.path.join(HERE, name))
def jwrite(cut, start, end, zoom, center):
    d = {"cut": cut, "start": start, "end": end,
         "keyframes": [{"file": f"{cut}_1.png", "from": start, "to": end}],
         "transition": "crossfade", "crossfade_sec": 0.5, "zoom": zoom, "zoom_center": center}
    with open(os.path.join(HERE, f'{cut}.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

save(Image.alpha_composite(board, load(os.path.join(ART, 'CU-20.png'))), 'cut_03_1.png')
jwrite('cut_03', 10, 15, [1.00, 1.05], [960, 450])
save(load(os.path.join(ART, 'CU-21.png')), 'cut_04_1.png')
jwrite('cut_04', 15, 20, [1.00, 1.03], [960, 480])
save(Image.alpha_composite(cream, load(os.path.join(ART, 'CU-22.png'))), 'cut_05_1.png')
jwrite('cut_05', 20, 30, [1.00, 1.30], [960, 470])
