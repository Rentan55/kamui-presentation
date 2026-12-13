#!/usr/bin/env python3
"""4-1 オープニング（cut_01・cut_02）のキーフレームと指示書を書き出す。
cut_01_1/2.png: 完成カレーライス（CU-10）＋湯気（C-STEAM 本番、位相違い）
cut_02_1.png  : CU-11 鍋いっぱいのカレー俯瞰
cut_02_2.png  : CU-12 お玉でカレーをすくう寄り
先に CU-10.py / CU-11.py / CU-12.py で素材を作っておく。"""
import json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(HERE, '..'))
COMMON = os.path.normpath(os.path.join(ART, '..', '..', 'common', 'out'))
W, H = 1920, 1080
CREAM = (255, 248, 236)

def com(name): return Image.open(os.path.join(COMMON, name)).convert('RGBA')
def art(name): return Image.open(os.path.join(ART, 'out', name)).convert('RGBA')
def put_bottom_center(canvas, im, x, y, scale=1.0):
    if scale != 1.0:
        im = im.resize((round(im.width*scale), round(im.height*scale)), Image.LANCZOS)
    canvas.alpha_composite(im, (round(x - im.width/2), round(y - im.height)))
def save(canvas, name):
    canvas.convert('RGB').save(os.path.join(HERE, name))

# ---- cut_01 ----
# 湯気 C-STEAM_steam_l_1/2（1枚に3本の帯）。ご飯とカレーの間の上に置く。先端は y310 より下（タイトル域 y160-300 を空ける）
STEAM_X, STEAM_BASE_Y, STEAM_SCALE = 940, 454, 0.62
def cut01(n):
    c = Image.new('RGBA', (W, H), CREAM + (255,))
    c.alpha_composite(art('CU-10.png'))
    put_bottom_center(c, com('C-STEAM_steam_l_%d.png' % n), STEAM_X, STEAM_BASE_Y, STEAM_SCALE)
    return c
save(cut01(1), 'cut_01_1.png'); save(cut01(2), 'cut_01_2.png')

# ---- cut_02 ----
BG_TOP = com('C-BG-STOVE-TOP_bg.png')
c = BG_TOP.copy()
c.alpha_composite(com('C-POT_top.png'), (960 - 491, 445 - 286))   # 鍋の中心 = pot_center
c.alpha_composite(art('CU-11.png'))
save(c, 'cut_02_1.png')

# CU-12: 斜め45度の手元寄り（コンロ45の背景＋鍋45＋カレー＋お玉＋手）を組んでから 1.25 倍に寄る
GRIP = (700, 335)        # CU-12.py の GRIP と同じ
ZOOM, ZC = 1.25, (900, 380)
c = com('C-BG-STOVE-45_bg.png')
c.alpha_composite(art('CU-12_pot.png'))
c.alpha_composite(art('CU-12.png'))
c.alpha_composite(com('C-HAND_ladle_grip.png'), (round(GRIP[0] - 248.3), round(GRIP[1] - 98.5)))
big = c.resize((round(W*ZOOM), round(H*ZOOM)), Image.LANCZOS)
ox, oy = round(ZC[0]*(ZOOM-1)), round(ZC[1]*(ZOOM-1))
save(big.crop((ox, oy, ox+W, oy+H)), 'cut_02_2.png')

# ---- 指示書 ----
def dump(name, d):
    with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1); f.write('\n')
dump('cut_01.json', {"cut": "cut_01", "start": 0.0, "end": 4.0,
    "keyframes": [{"file": "cut_01_1.png", "from": 0.0, "to": 1.0}, {"file": "cut_01_2.png", "from": 1.0, "to": 2.0},
                  {"file": "cut_01_1.png", "from": 2.0, "to": 3.0}, {"file": "cut_01_2.png", "from": 3.0, "to": 4.0}],
    "transition": "crossfade", "crossfade_sec": 0.3, "zoom": [1.00, 1.05], "zoom_center": [960, 520],
    "note": "湯気の位相違い2枚の交互切替（ゆらぎ）。タイトルは組み立てで重ねる（y160-300 は空けてある）"})
dump('cut_02.json', {"cut": "cut_02", "start": 4.0, "end": 10.0,
    "keyframes": [{"file": "cut_02_1.png", "from": 0.0, "to": 3.0, "zoom": [1.00, 1.05]},
                  {"file": "cut_02_2.png", "from": 3.0, "to": 6.0, "zoom": [1.00, 1.00]}],
    "transition": "crossfade", "crossfade_sec": 0.5, "zoom": [1.00, 1.05], "zoom_center": [960, 445],
    "note": "CU-11（俯瞰）は 100→105% ズームイン、CU-12 は静止（keyframes の zoom が優先）。クロスフェードは 3.0 秒の境目"})
