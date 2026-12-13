#!/usr/bin/env python3
"""カレー 4-5 時短カット（cut_20〜cut_22）のキーフレームと指示書。標準ライブラリ＋Pillow。
使い方: python3 cooking/curry/art/cuts/compose_4-5.py
先に CU-60〜CU-67（cooking/curry/art/CU-6x.py）を実行して out/ に PNG を作っておく。文字・数値枠・字幕は描かない。"""
import json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..')
COMMON = os.path.join(HERE, '..', '..', '..', 'common', 'out')

def load(path):
    return Image.open(path).convert('RGBA')
def cm(n): return load(os.path.join(COMMON, n))
def cu(n): return load(os.path.join(ART, 'out', n))

def put(fr, im, anchor, target):
    """im の anchor（PNG 内座標）を target（1920座標）に合わせて貼る。"""
    fr.alpha_composite(im, (target[0] - anchor[0], target[1] - anchor[1]))

def stage_top():
    fr = cm('C-BG-STOVE-TOP_bg.png')
    put(fr, cm('C-FIRE_stove_top_weak.png'), (87, 89), (960, 445))     # 弱火（鍋の下）
    put(fr, cm('C-POT_top.png'), (491, 286), (960, 445))
    return fr

def stage45(fire):
    fr = cm('C-BG-STOVE-45_bg.png')
    put(fr, cm('C-POT_45.png'), (451, 106), (960, 285))
    if fire:
        # 弱火の炎。鍋の底に隠れるので、1.6倍にして鍋底の手前側（前半分）だけ鍋の前に出す
        f = cm('C-FIRE_stove_45_weak.png')
        k = 1.6
        f = f.resize((round(f.width * k), round(f.height * k)), Image.LANCZOS)
        lay = Image.new('RGBA', fr.size, (0, 0, 0, 0))
        lay.alpha_composite(f, (round(960 - 170 * k), round(566 - 93 * k)))
        a = lay.getchannel('A')
        a.paste(0, (0, 0, 1920, 562))
        lay.putalpha(a)
        fr.alpha_composite(lay)
    return fr

def save(fr, name):
    fr.convert('RGB').save(os.path.join(HERE, name))

# cut_20: 泡 少→中→多（鍋・手・木べらは同位置）＋時計（針が進む）
for n, (cuid, clock) in enumerate((('CU-60.png', 'CU-63.png'), ('CU-61.png', 'CU-63_2.png'), ('CU-62.png', 'CU-63_3.png')), 1):
    fr = stage_top()
    fr.alpha_composite(cu(cuid))
    fr.alpha_composite(cu(clock), (290, 250))      # 160x160 → x300-440, y260-400
    save(fr, f'cut_20_{n}.png')

# cut_21: ①木べらで混ぜる ②お玉ですくう
for n, cuid in enumerate(('CU-64.png', 'CU-65.png'), 1):
    fr = stage45(True)
    fr.alpha_composite(cu(cuid))
    save(fr, f'cut_21_{n}.png')

# cut_22: ①つまみに手を伸ばす（炎 弱） ②炎が消えた
fr = stage45(True); fr.alpha_composite(cu('CU-66.png')); save(fr, 'cut_22_1.png')
fr = stage45(False); fr.alpha_composite(cu('CU-67.png')); save(fr, 'cut_22_2.png')

def w(name, d):
    with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2); f.write('\n')

w('cut_20.json', {"cut": "cut_20", "start": 130, "end": 135,
    "keyframes": [{"file": "cut_20_1.png", "from": 130, "to": 131.67}, {"file": "cut_20_2.png", "from": 131.67, "to": 133.33},
                  {"file": "cut_20_3.png", "from": 133.33, "to": 135}],
    "transition": "crossfade", "crossfade_sec": 0.3, "zoom": [1.00, 1.05], "zoom_center": [960, 445]})
w('cut_21.json', {"cut": "cut_21", "start": 135, "end": 140,
    "keyframes": [{"file": "cut_21_1.png", "from": 135, "to": 137.5}, {"file": "cut_21_2.png", "from": 137.5, "to": 140}],
    "transition": "crossfade", "crossfade_sec": 0.5, "zoom": [1.00, 1.10], "zoom_center": [960, 300]})
w('cut_22.json', {"cut": "cut_22", "start": 140, "end": 145,
    "keyframes": [{"file": "cut_22_1.png", "from": 140, "to": 142.5}, {"file": "cut_22_2.png", "from": 142.5, "to": 145}],
    "transition": "cut", "crossfade_sec": 0, "zoom": [1.00, 1.05], "zoom_center": [1100, 480]})
