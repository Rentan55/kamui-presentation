#!/usr/bin/env python3
"""カレー 4-3 下ごしらえ（cut_06〜cut_09）キーフレーム合成。標準ライブラリ＋Pillow のみ。
共通素材の PNG（cooking/common/out）と素材 CU-30〜CU-39 の PNG を重ねるだけ。文字は入れない。"""
import json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
COMMON = os.path.join(os.path.dirname(os.path.dirname(ART)), 'common', 'out')

def com(n): return Image.open(os.path.join(COMMON, n)).convert('RGBA')
def cu(n): return Image.open(os.path.join(ART, 'out', n)).convert('RGBA')

def put(base, sp, cx, cy, scale=1.0, rot=0, flip=False):
    """スプライトの中心を (cx,cy) に置く。"""
    if flip: sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    if scale != 1.0: sp = sp.resize((round(sp.width*scale), round(sp.height*scale)), Image.LANCZOS)
    if rot: sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    base.paste(sp, (round(cx - sp.width/2), round(cy - sp.height/2)), sp)

def put_anchor(base, sp, anchor, target, scale=1.0, rot=0):
    """スプライト内の点 anchor が target に来るように置く（回転は anchor まわり）。"""
    w, h = sp.size
    if scale != 1.0:
        sp = sp.resize((round(w*scale), round(h*scale)), Image.LANCZOS)
        anchor = (anchor[0]*scale, anchor[1]*scale); w, h = sp.size
    if rot:
        import math
        big = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
        a = math.radians(-rot)       # PIL の rotate は反時計回り（画面座標では y 下向き）
        dx, dy = anchor[0]-w/2, anchor[1]-h/2
        nx = dx*math.cos(a) - dy*math.sin(a); ny = dx*math.sin(a) + dy*math.cos(a)
        anchor = (big.width/2 + nx, big.height/2 + ny); sp = big
    base.paste(sp, (round(target[0]-anchor[0]), round(target[1]-anchor[1])), sp)

def bg():
    return Image.open(os.path.join(COMMON, 'C-BG-BOARD_bg.png')).convert('RGB')

HAND = com('C-HAND_cat_hand.png'); HAND_PRESS = (646.0, 186.7)
KNIFE45 = com('C-KNIFE_45.png'); KNIFET = com('C-KNIFE_top.png')

def cat_hand(base, press, scale=0.8):
    put_anchor(base, HAND, HAND_PRESS, press, scale)

def knife(base, sp, tip, scale, rot=0):
    put_anchor(base, sp, (9, 48), tip, scale, rot)

def out(img, name):
    img.convert('RGB').save(os.path.join(HERE, name))

def write_json(cut, start, end, kfs, zoom, center):
    d = {"cut": cut, "start": start, "end": end,
         "keyframes": [{"file": f, "from": a, "to": b} for f, a, b in kfs],
         "transition": "crossfade", "crossfade_sec": 0.5, "zoom": zoom, "zoom_center": center}
    with open(os.path.join(HERE, cut + '.json'), 'w', encoding='utf-8') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)

def main():
    # ---------------- cut_06 玉ねぎ（斜め45度）----------------
    b = bg(); put(b, cu('CU-30.png'), 1010, 520)
    knife(b, KNIFE45, (1030, 430), 0.72, -4); cat_hand(b, (880, 490)); out(b, 'cut_06_1.png')
    b = bg(); put(b, cu('CU-31.png'), 1060, 520, 0.85)
    knife(b, KNIFE45, (1010, 640), 0.72, 2); cat_hand(b, (840, 505)); out(b, 'cut_06_2.png')
    write_json('cut_06', 30, 40, [('cut_06_1.png', 30, 35), ('cut_06_2.png', 35, 40)], [1.00, 1.12], [900, 470])

    # ---------------- cut_07 にんじん（真上）----------------
    b = bg(); put(b, cu('CU-32.png'), 930, 500)
    knife(b, KNIFET, (1040, 410), 0.75, -3); cat_hand(b, (770, 495)); out(b, 'cut_07_1.png')
    b = bg(); put(b, cu('CU-33.png'), 1140, 480, 0.9)
    knife(b, KNIFET, (880, 640), 0.8, 0); cat_hand(b, (860, 470)); out(b, 'cut_07_2.png')
    write_json('cut_07', 40, 44, [('cut_07_1.png', 40, 42), ('cut_07_2.png', 42, 44)], [1.00, 1.06], [960, 470])

    # ---------------- cut_08 じゃがいも→ボウル（斜め45度）----------------
    b = bg(); put(b, cu('CU-34_cut.png'), 720, 470, 1.0); put(b, cu('CU-35.png'), 1240, 470, 1.0)
    knife(b, KNIFE45, (420, 640), 0.7, 0); out(b, 'cut_08_1.png')
    b = bg(); put(b, cu('CU-35_potato.png'), 1240, 470, 1.0)
    knife(b, KNIFE45, (420, 640), 0.7, 0); out(b, 'cut_08_2.png')
    write_json('cut_08', 44, 50, [('cut_08_1.png', 44, 47), ('cut_08_2.png', 47, 50)], [1.00, 1.05], [960, 470])

    # ---------------- cut_09 豚肉→バット（真上）----------------
    b = bg(); put(b, cu('CU-37.png'), 930, 490, 1.15)
    knife(b, KNIFET, (1060, 400), 0.8, -3); cat_hand(b, (760, 480)); out(b, 'cut_09_1.png')
    b = bg(); put(b, cu('CU-38.png'), 980, 480, 1.1)
    knife(b, KNIFET, (900, 650), 0.8, 0); cat_hand(b, (700, 470)); out(b, 'cut_09_2.png')
    b = bg(); put(b, cu('CU-39.png'), 960, 455, 1.0); out(b, 'cut_09_3.png')
    write_json('cut_09', 50, 60, [('cut_09_1.png', 50, 53), ('cut_09_2.png', 53, 56), ('cut_09_3.png', 56, 60)],
               [1.10, 1.00], [960, 450])

if __name__ == '__main__':
    main()
