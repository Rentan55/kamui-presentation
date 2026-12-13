#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""4-4 調理（cut_10〜cut_19）のキーフレーム合成。標準ライブラリ＋Pillow だけ。
共通素材（cooking/common/out）と CU-4x/5x 素材（../out）を重ねて 1920x1080 RGB を cut_XX_N.png に出す。
指示書 cut_XX.json も同時に書く。文字・数値枠・字幕は描かない。
使い方: python3 compose_4-4.py"""
import os, json, math
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CU = os.path.join(HERE, '..', 'out')
CM = os.path.join(HERE, '..', '..', '..', 'common', 'out')
W, H = 1920, 1080

def com(name): return Image.open(os.path.join(CM, name)).convert('RGBA')
def cu(name):
    im = Image.open(os.path.join(CU, name)); im.load()
    a = tuple(int(v) for v in im.info['anchor'].split(','))
    return im.convert('RGBA'), a

def put(base, im, anchor, pos, rot=0, scale=1.0, flip=False, vflip=False):
    """im の anchor を base の pos に合わせて重ねる。rot は anchor 中心（反時計回りが正）。"""
    ax, ay = anchor
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT); ax = im.width - ax
    if vflip:
        im = im.transpose(Image.FLIP_TOP_BOTTOM); ay = im.height - ay
    if scale != 1.0:
        im = im.resize((round(im.width*scale), round(im.height*scale)), Image.LANCZOS)
        ax, ay = ax*scale, ay*scale
    if rot:
        R = int(math.hypot(im.width, im.height)) + 4
        t = Image.new('RGBA', (2*R, 2*R), (0, 0, 0, 0)); t.paste(im, (R-round(ax), R-round(ay)))
        im = t.rotate(rot, resample=Image.BICUBIC, center=(R, R)); ax = ay = R
    base.paste(im, (round(pos[0]-ax), round(pos[1]-ay)), im)

def put_cu(base, name, pos, **kw):
    im, a = cu(name); put(base, im, a, pos, **kw)

def put_com(base, name, anchor, pos, **kw):
    put(base, com(name), anchor, pos, **kw)

# ---- 背景・鍋・炎 ----
TOP_C = (960, 445)          # 俯瞰：鍋の中心
POT45 = (960, 285)          # 45度：鍋の口の楕円の中心（anchor）
CONT45 = (960, 289)         # 45度：contents_ellipse の中心
BASE45 = (960, 485)         # 45度：鍋底の中心＝炎の輪の中心

FIRE_TOP = {'weak': 'CU-57_fire_top_weak.png', 'mid': 'CU-57_fire_top_mid.png'}
FIRE_45 = {'weak': ('C-FIRE_stove_45_weak.png', (170, 93)), 'mid': ('C-FIRE_stove_45_mid.png', (174, 154)),
           'strong': ('C-FIRE_stove_45_strong.png', (180, 160))}

def top_base(fire=None):
    b = com('C-BG-STOVE-TOP_bg.png').convert('RGBA')
    if fire:     # 炎は鍋の下から縁にのぞく（共通の炎を拡大して鍋の後ろに置く）
        put_cu(b, FIRE_TOP[fire], TOP_C)
    put_com(b, 'C-POT_top.png', (491, 286), TOP_C)
    return b

def b45_base(knob='on'):
    b = com('C-BG-STOVE-45_bg.png').convert('RGBA')
    if knob:
        put_com(b, 'C-BG-STOVE-45_knob_%s.png' % knob, (52, 66), (1400, 688))
    return b

def pot45(b, fire=None, lid=False):
    put_com(b, 'C-POT_45.png', (451, 106), POT45)
    if fire:
        f, a = FIRE_45[fire]; put_com(b, f, a, BASE45)

def zoom_crop(img, center, k):
    """寄り：center を中心に 1/k の範囲を切り出して 1920x1080 に拡大（LANCZOS）。"""
    w, h = round(W/k), round(H/k)
    x0 = min(max(round(center[0]-w/2), 0), W-w); y0 = min(max(round(center[1]-h/2), 0), H-h)
    return img.convert('RGB').crop((x0, y0, x0+w, y0+h)).resize((W, H), Image.LANCZOS)

def save(img, cut, n):
    img.convert('RGB').save(os.path.join(HERE, '%s_%d.png' % (cut, n)))

def spec(cut, start, end, frames, zoom, center, crossfade=0.5):
    d = {"cut": cut, "start": start, "end": end,
         "keyframes": [{"file": "%s_%d.png" % (cut, i+1), "from": f, "to": t} for i, (f, t) in enumerate(frames)],
         "transition": "crossfade", "crossfade_sec": crossfade, "zoom": zoom, "zoom_center": list(center)}
    json.dump(d, open(os.path.join(HERE, cut + '.json'), 'w'), ensure_ascii=False, indent=1)

# ================= cut_10 俯瞰 中火：油→炒め =================
def cut_10():
    b = top_base('mid'); put_cu(b, 'CU-41_oil_top.png', TOP_C); save(b, 'cut_10', 1)
    b = top_base('mid'); put_cu(b, 'CU-41_top.png', TOP_C)
    put_cu(b, 'CU-40_top.png', (1000, 470)); save(b, 'cut_10', 2)
    spec('cut_10', 60.0, 72.0, [(60.0, 64.0), (64.0, 72.0)], [1.00, 1.08], TOP_C)

# ================= cut_11 45度 中火：じゃがいも・にんじんを加える =================
COL = (430, 612)            # ざるの底の中心
def cut_11():
    b = b45_base(); pot45(b, None)
    put_cu(b, 'CU-42_45.png', CONT45)
    put_cu(b, 'CU-56_full.png', COL)
    # 移動の始点：ざるから鍋へ向かう途中のじゃがいも・にんじん
    for (x, y, r) in ((560, 430, 14), (660, 340, -10), (760, 290, 8)):
        put_cu(b, 'CU-56_potato.png', (x, y), rot=r)
    for (x, y, r) in ((610, 360, 20), (710, 300, -15)):
        put_cu(b, 'CU-43_carrot.png', (x, y), rot=r)
    f, a = FIRE_45['mid']; put_com(b, f, a, BASE45)
    save(b, 'cut_11', 1)
    b = b45_base(); pot45(b, None)
    put_cu(b, 'CU-43_45.png', CONT45)
    put_cu(b, 'CU-40_45.png', (1000, 312))
    put_cu(b, 'CU-56_empty.png', COL)
    f, a = FIRE_45['mid']; put_com(b, f, a, BASE45)
    save(b, 'cut_11', 2)
    spec('cut_11', 72.0, 82.0, [(72.0, 77.5), (77.5, 82.0)], [1.00, 1.10], (960, 400))


# ================= cut_12 俯瞰 中火：水を注ぐ→沸騰 =================
def cut_12():
    b = top_base('mid'); put_cu(b, 'CU-43_top.png', TOP_C)
    put_cu(b, 'CU-44_top.png', (1000, 490)); save(b, 'cut_12', 1)
    b = top_base('mid'); put_cu(b, 'CU-45_boil_top.png', TOP_C); save(b, 'cut_12', 2)
    spec('cut_12', 82.0, 87.0, [(82.0, 84.5), (84.5, 87.0)], [1.00, 1.05], TOP_C)

def steam45(b, n, x=960, y=268):
    nm = 'C-STEAM_steam_s_%d.png' % (1 + n % 2)
    _w, _h = Image.open(os.path.join(CM, nm)).size; a = (_w//2, _h)
    put_com(b, nm, a, (x, y), scale=0.7)

# ================= cut_13 45度 中火：アクをお玉ですくう =================
def cut_13():
    b = b45_base(); pot45(b, 'mid')
    put_cu(b, 'CU-45_boil_45.png', CONT45); put_cu(b, 'CU-46_scum_many.png', CONT45)
    put_cu(b, 'CU-46_ladle_empty.png', (850, 322), rot=0)
    steam45(b, 0); save(b, 'cut_13', 1)
    b = b45_base(); pot45(b, 'mid')
    put_cu(b, 'CU-45_boil_45.png', CONT45); put_cu(b, 'CU-46_scum_few.png', CONT45)
    put_cu(b, 'CU-46_ladle_full.png', (1120, 250), rot=-12)
    steam45(b, 1); save(b, 'cut_13', 2)
    spec('cut_13', 87.0, 92.0, [(87.0, 89.5), (89.5, 92.0)], [1.00, 1.10], (1000, 330))

# ================= cut_14 俯瞰 弱火：ふたをする =================
def cut_14():
    b = top_base('weak'); put_cu(b, 'CU-45_calm_top.png', TOP_C)
    put_com(b, 'C-POT_lid_top.png', (298, 298), (1135, 440), scale=1.05)
    save(b, 'cut_14', 1)
    b = top_base('weak'); put_com(b, 'C-POT_lid_top.png', (298, 298), TOP_C)
    save(b, 'cut_14', 2)
    spec('cut_14', 92.0, 97.0, [(92.0, 94.5), (94.5, 97.0)], [1.00, 1.04], TOP_C)

# ================= cut_15 45度 弱火：15分後→竹串 =================
POTATO_AT = (945, 300)
def cut_15():
    Image.open(os.path.join(CU, 'CU-49.png')).convert('RGB').save(os.path.join(HERE, 'cut_15_1.png'))
    for n, tip in ((2, (985, 280)), (3, (948, 304))):
        b = b45_base(); pot45(b, 'weak')
        put_cu(b, 'CU-45_calm_45.png', CONT45)
        put_cu(b, 'CU-48_potato.png', POTATO_AT, scale=0.66)
        put_cu(b, 'CU-48_skewer.png', tip)
        steam45(b, n)
        b = zoom_crop(b, (980, 400), 1.35)
        save(b, 'cut_15', n)
    spec('cut_15', 97.0, 102.0, [(97.0, 98.0), (98.0, 100.0), (100.0, 102.0)], [1.00, 1.12], (950, 300))

# ================= cut_16 45度：ふたを取る→火を止める→消えたバーナー =================
LID_REST = (1450, 215)
def cut_16():
    # 1) ふたを手でつまんで持ち上げる（炎はまだ弱火）。ふたは鍋の後ろ側（右上）へ
    b = b45_base('on')
    pot45(b, 'weak'); put_cu(b, 'CU-45_calm_45.png', CONT45)
    LID1 = (1130, 262)
    put_com(b, 'C-POT_lid_45.png', (288, 140), LID1)
    put_com(b, 'C-HAND_chopsticks_grip.png', (635, 46), (LID1[0]-5, LID1[1]-112), flip=True)
    save(b, 'cut_16', 1)
    # 2) ふたは右上に置いた。つまみに手を添えて OFF に回す（炎が消える）
    b = b45_base(None)
    put_com(b, 'C-POT_lid_45.png', (288, 140), LID_REST)
    pot45(b, None); put_cu(b, 'CU-45_calm_45.png', CONT45)
    put_com(b, 'C-BG-STOVE-45_knob_off.png', (52, 66), (1400, 688))
    put_com(b, 'C-HAND_knob_turn.png', (133, 92), (1400, 688), vflip=True)
    save(b, 'cut_16', 2)
    # 3) 火が消えたバーナー（炎なし・細い煙）
    b = b45_base(None)
    put_com(b, 'C-POT_lid_45.png', (288, 140), LID_REST)
    pot45(b, None); put_cu(b, 'CU-45_calm_45.png', CONT45)
    put_com(b, 'C-BG-STOVE-45_knob_off.png', (52, 66), (1400, 688))
    put_cu(b, 'CU-51_wisp.png', (715, 560), scale=0.7); put_cu(b, 'CU-51_wisp.png', (1215, 556), scale=0.7)
    save(b, 'cut_16', 3)
    spec('cut_16', 102.0, 109.0, [(102.0, 104.5), (104.5, 106.5), (106.5, 109.0)], [1.00, 1.08], (1400, 688))

# ================= cut_17 俯瞰 火なし：ルウを割り入れる→溶かす =================
def cut_17():
    b = top_base(None); put_cu(b, 'CU-45_calm_top.png', TOP_C)
    put_cu(b, 'CU-52_top.png', (1090, 330), rot=8); save(b, 'cut_17', 1)
    b = top_base(None); put_cu(b, 'CU-53_top.png', TOP_C)
    put_cu(b, 'CU-54_top.png', (1000, 470)); save(b, 'cut_17', 2)
    spec('cut_17', 109.0, 116.0, [(109.0, 112.0), (112.0, 116.0)], [1.00, 1.08], TOP_C)

# ================= cut_18 45度：再点火→弱火 =================
def cut_18():
    b = b45_base('on'); pot45(b, None); put_cu(b, 'CU-53_45.png', CONT45)
    f, a = FIRE_45['weak']; put_com(b, f, a, (BASE45[0], BASE45[1]+30), scale=0.55)
    put_cu(b, 'CU-51_spark.png', (800, 560)); put_cu(b, 'CU-51_spark.png', (1130, 548), scale=0.8)
    save(zoom_crop(b, (960, 470), 1.5), 'cut_18', 1)
    b = b45_base('on'); pot45(b, 'weak'); put_cu(b, 'CU-53_45.png', CONT45)
    save(zoom_crop(b, (960, 470), 1.5), 'cut_18', 2)
    spec('cut_18', 116.0, 123.0, [(116.0, 118.5), (118.5, 123.0)], [1.00, 1.12], (960, 540))

# ================= cut_19 俯瞰 弱火：底から混ぜる =================
def cut_19():
    b = top_base('weak'); put_cu(b, 'CU-53_top.png', TOP_C)
    put_cu(b, 'CU-40_top.png', (870, 510), rot=6); save(b, 'cut_19', 1)
    b = top_base('weak'); put_cu(b, 'CU-55_top.png', TOP_C)
    put_cu(b, 'CU-40_top.png', (1050, 410), rot=-8); save(b, 'cut_19', 2)
    spec('cut_19', 123.0, 130.0, [(123.0, 126.0), (126.0, 130.0)], [1.00, 1.08], TOP_C)

if __name__ == '__main__':
    import sys
    only = sys.argv[1:]
    for name, fn in list(globals().items()):
        if name.startswith('cut_') and callable(fn) and (not only or name in only):
            fn(); print('done', name)
