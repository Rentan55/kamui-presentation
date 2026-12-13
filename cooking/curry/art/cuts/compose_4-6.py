#!/usr/bin/env python3
"""4-6 盛り付け（cut_23〜cut_25）のキーフレームと指示書を作る。標準ライブラリ＋Pillow のみ。
使い方: python3 compose_4-6.py  -> cut_23_1/2.png cut_24_1/2.png cut_25_1/2.png と cut_23〜25.json（同じフォルダ）
素材: ../out/CU-70〜CU-75（全画面 RGBA）、共通素材 C-PLATE_curry_top / C-STEAM_steam_l_1。背景 #FFF8EC の無地。
道具 CU-72（お玉）・CU-76（しゃもじ）は動かすので json の "sprites" に始点・終点を書く。"""
import json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..', 'out')
COMMON = os.path.join(HERE, '..', '..', '..', 'common', 'out')
BG = (255, 248, 236)
W, H = 1920, 1080

def base():
    return Image.new('RGBA', (W, H), BG + (255,))

def put(canvas, path, xy=(0, 0), scale=1.0):
    im = Image.open(path).convert('RGBA')
    if scale != 1.0:
        im = im.resize((round(im.width*scale), round(im.height*scale)), Image.LANCZOS)
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); layer.paste(im, xy)
    return Image.alpha_composite(canvas, layer)

def save(im, name):
    im.convert('RGB').save(os.path.join(HERE, name))

def write_json(cut, start, end, kfs, zoom, center, sprites=None):
    d = {"cut": cut, "start": start, "end": end,
         "keyframes": [{"file": f, "from": a, "to": b} for f, a, b in kfs],
         "transition": "crossfade", "crossfade_sec": 0.5,
         "zoom": zoom, "zoom_center": center}
    if sprites:
        d["sprites"] = sprites
    with open(os.path.join(HERE, cut + '.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

# ---- cut_23：空の皿 → ご飯を盛った皿（俯瞰） ----
c = base()
c = put(c, os.path.join(COMMON, 'C-PLATE_curry_top.png'), (486, 203), 0.85)
save(c, 'cut_23_1.png')
save(put(base(), os.path.join(ART, 'CU-70.png')), 'cut_23_2.png')
write_json('cut_23', 145.0, 149.0,
           [('cut_23_1.png', 145.0, 147.0), ('cut_23_2.png', 147.0, 149.0)],
           [1.00, 1.06], [960, 452],
           [{"file": "../out/CU-76.png", "anchor": [670, 298], "note": "しゃもじの刃の中心。画面左から皿のご飯の位置へ入り、また左へ戻る",
             "path": [{"t": 145.0, "xy": [150, 500]}, {"t": 147.0, "xy": [800, 470]},
                      {"t": 147.5, "xy": [800, 470]}, {"t": 149.0, "xy": [150, 500]}]}])

# ---- cut_24：ご飯だけ → カレーをかけた後（俯瞰） ----
save(put(base(), os.path.join(ART, 'CU-70.png')), 'cut_24_1.png')
save(put(base(), os.path.join(ART, 'CU-73.png')), 'cut_24_2.png')
write_json('cut_24', 149.0, 153.0,
           [('cut_24_1.png', 149.0, 151.0), ('cut_24_2.png', 151.0, 153.0)],
           [1.06, 1.12], [960, 452],
           [{"file": "../out/CU-72.png", "anchor": [276, 574], "note": "お玉の椀の中心。右上から皿の右側へ入り、また右上へ戻る",
             "path": [{"t": 149.0, "xy": [1620, 120]}, {"t": 151.0, "xy": [1180, 440]},
                      {"t": 151.5, "xy": [1180, 440]}, {"t": 153.0, "xy": [1620, 120]}]}])

# ---- cut_25：具なし → 具をのせた（斜め45度）＋湯気 ----
save(put(base(), os.path.join(ART, 'CU-74.png')), 'cut_25_1.png')
c = put(base(), os.path.join(ART, 'CU-75.png'))
for x in (960,):                       # 湯気の根もと（下端中央）
    im = Image.open(os.path.join(COMMON, 'C-STEAM_steam_l_1.png')).convert('RGBA')
    c = put(c, os.path.join(COMMON, 'C-STEAM_steam_l_1.png'), (x - im.width//2, 430 - im.height))
save(c, 'cut_25_2.png')
write_json('cut_25', 153.0, 160.0,
           [('cut_25_1.png', 153.0, 155.5), ('cut_25_2.png', 155.5, 160.0)],
           [1.00, 1.18], [1130, 520])
print('done')
