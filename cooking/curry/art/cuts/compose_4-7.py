#!/usr/bin/env python3
"""カレー 4-7 まとめ（cut_26〜cut_28）のキーフレームと指示書。標準ライブラリ＋Pillow。
使い方: python3 cooking/curry/art/cuts/compose_4-7.py
先に python3 cooking/curry/art/CU-80.py で CU-80.png を作っておく。cut_28 は共通素材 C-ENDCARD を参照するだけ。"""
import json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..')
COMMON = os.path.join(HERE, '..', '..', '..', 'common', 'out')
BG = (255, 248, 236)

dish = Image.open(os.path.join(ART, 'out', 'CU-80.png')).convert('RGBA')
steam = [Image.open(os.path.join(COMMON, f'C-STEAM_steam_l_{i}.png')).convert('RGBA') for i in (1, 2)]

def base():
    return Image.alpha_composite(Image.new('RGBA', (1920, 1080), BG + (255,)), dish)

def put_steam(fr, im, bx, by):
    """湯気を下端中央 (bx,by) に置く。"""
    fr.alpha_composite(im, (bx - im.width // 2, by - im.height))

# cut_26: 湯気は 1 組。_1 と _2 を切り替えてゆらぎ（根もとを少し動かす）
for n, (i, dx, dy) in enumerate(((0, 0, 0), (1, 6, -6)), 1):
    fr = base()
    put_steam(fr, steam[i], 960 + dx, 392 + dy)
    fr.convert('RGB').save(os.path.join(HERE, f'cut_26_{n}.png'))

# cut_27: 同じ絵（湯気なし）を #FFF8EC と 35:65 で単純に混ぜる（ぼかしなし）
fr = base().convert('RGB')
Image.blend(Image.new('RGB', (1920, 1080), BG), fr, 0.35).save(os.path.join(HERE, 'cut_27_1.png'))

def w(name, d):
    with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2); f.write('\n')

w('cut_26.json', {"cut": "cut_26", "start": 160, "end": 164,
    "keyframes": [{"file": "cut_26_1.png", "from": 160, "to": 162}, {"file": "cut_26_2.png", "from": 162, "to": 164}],
    "transition": "crossfade", "crossfade_sec": 0.5, "zoom": [1.00, 1.10], "zoom_center": [960, 440]})
w('cut_27.json', {"cut": "cut_27", "start": 164, "end": 172,
    "keyframes": [{"file": "cut_27_1.png", "from": 164, "to": 172}],
    "transition": "crossfade", "crossfade_sec": 0.5, "zoom": [1.00, 1.00], "zoom_center": [960, 540]})
w('cut_28.json', {"cut": "cut_28", "start": 172, "end": 180,
    "keyframes": [{"file": "../../../common/out/C-ENDCARD_curry.png", "from": 172, "to": 180}],
    "transition": "crossfade", "crossfade_sec": 0.5, "zoom": [1.00, 1.00], "zoom_center": [960, 540]})
