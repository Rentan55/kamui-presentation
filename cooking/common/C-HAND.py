#!/usr/bin/env python3
"""C-HAND: 手（猫の手・鍋の持ち手・菜箸・木べら/お玉・つまみ）
カレー用 本番（3本の基準）。3本共通の共通素材。
画風の基準: cooking/curry/art/trial/cut_01_color.py（ユーザーがOKした画風）
標準ライブラリ＋Pillow のみ・1本で完結。
使い方: python3 cooking/common/C-HAND.py --out-dir cooking/common/out
出力: <out-dir>/C-HAND_<variant>.png と <out-dir>/C-HAND.json（manifest）"""
import argparse, json, math, os, random
from PIL import Image, ImageDraw, ImageChops

random.seed(2026)          # 乱数を使うならシード固定（現在は未使用）
S = 2                      # 1920座標 -> 4K（2倍）で描いて LANCZOS 縮小
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def dark(c, k=0.85): return tuple(int(round(v * k)) for v in c)
# パレット（これ以外の色は使わない。影は各色を15%暗くした色）
BG = hexc('FFF8EC'); LINE = hexc('4A2C1A'); YELLOW = hexc('FFD54A'); RED = hexc('D9534F')
WHITE = (255, 255, 255); POTC = hexc('9AA5B1'); BOARD = hexc('D9B48A'); PLATEC = WHITE
SKIN = hexc('F5CBA7'); FLAME = hexc('FF7A2F'); FLAME2 = hexc('FFD54A')
LW, DW = 6, 3              # 主線・細部（1920座標）

def arc(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx*math.cos(math.radians(a0 + (a1-a0)*i/n)),
             cy + ry*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]
def ell(cx, cy, rx, ry, rot=0, n=160):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(cx + rx*math.cos(2*math.pi*i/n)*c - ry*math.sin(2*math.pi*i/n)*s,
             cy + rx*math.cos(2*math.pi*i/n)*s + ry*math.sin(2*math.pi*i/n)*c) for i in range(n)]
def rrect(x0, y0, x1, y1, r):
    return (arc(x1-r, y0+r, r, r, -90, 0) + arc(x1-r, y1-r, r, r, 0, 90) +
            arc(x0+r, y1-r, r, r, 90, 180) + arc(x0+r, y0+r, r, r, 180, 270))
def capsule(p0, p1, w):
    th = math.degrees(math.atan2(p1[1]-p0[1], p1[0]-p0[0])); r = w/2
    return arc(p1[0], p1[1], r, r, th-90, th+90) + arc(p0[0], p0[1], r, r, th+90, th+270)
def xf(pts, tx=0, ty=0, ang=0, sx=1, sy=1):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    out = []
    for x, y in pts:
        x *= sx; y *= sy
        out.append((x*c - y*s + tx, x*s + y*c + ty))
    return out
def smooth(pts, closed=True, n=14):
    out = []; m = len(pts)
    for i in (range(m) if closed else range(m-1)):
        p0 = pts[(i-1) % m] if closed or i > 0 else pts[i]
        p1 = pts[i]; p2 = pts[(i+1) % m]
        p3 = pts[(i+2) % m] if closed or i+2 < m else p2
        for k in range(n):
            t = k/n
            out.append(tuple(0.5*((2*p1[j]) + (-p0[j]+p2[j])*t + (2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t
                                  + (-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t**3) for j in (0, 1)))
    out.append(out[0] if closed else pts[-1])
    return out

class Art:
    """4Kキャンバス。座標は1920基準（1x）で受け取り内部で2倍する。"""
    def __init__(s, w, h, bg=None):
        s.w, s.h = w, h
        s.img = Image.new('RGBA', (w*S, h*S), (bg + (255,)) if bg else (0, 0, 0, 0))
    def P(s, p): return (p[0]*S, p[1]*S)
    def mask_of(s, pts):
        m = Image.new('L', s.img.size, 0)
        ImageDraw.Draw(m).polygon([s.P(p) for p in pts], fill=255)
        return m
    def solid(s, mask, color):
        layer = Image.new('RGBA', s.img.size, color + (255,)); layer.putalpha(mask)
        s.img = Image.alpha_composite(s.img, layer)
    def alpha_fill(s, mask, color, alpha):
        layer = Image.new('RGBA', s.img.size, color + (0,))
        layer.putalpha(mask.point(lambda v: int(v*alpha/255)))
        s.img = Image.alpha_composite(s.img, layer)
    def stroke(s, pts, w=LW, color=LINE, closed=False):
        d = ImageDraw.Draw(s.img)
        q = [s.P(p) for p in pts]
        if closed: q = q + [q[0]]
        d.line(q, fill=color + (255,), width=int(w*S), joint='curve')
        r = w*S/2
        for x, y in (q if len(q) < 400 else q[::2] + [q[-1]]):   # 端点・折れ点に丸
            d.ellipse((x-r, y-r, x+r, y+r), fill=color + (255,))
    def hilite(s, cx, cy, rx, ry, rot=0, clip=None):
        """白60%の小楕円（左上に1つ）。clip=マスクではみ出しを防ぐ。"""
        hm = s.mask_of(ell(cx, cy, rx, ry, rot, 48))
        if clip is not None: hm = ImageChops.multiply(hm, clip)
        s.alpha_fill(hm, WHITE, 153)
    def shape(s, pts, fill, shade=None, hl=None, off=(14, 12), line_w=LW, holes=(), outline=True, shading=True):
        """単色塗り＋右下の影1段＋左上のハイライト＋丸端の主線。"""
        m = s.mask_of(pts)
        for h in holes: m = ImageChops.subtract(m, s.mask_of(h))
        s.solid(m, fill)
        if shading:
            sh = ImageChops.subtract(m, ImageChops.offset(m, -int(round(off[0]*S)), -int(round(off[1]*S))))
            sh = ImageChops.multiply(sh, m)
            s.solid(sh, shade or dark(fill))
        if hl: s.hilite(*hl, clip=m)
        if outline:
            s.stroke(pts, line_w, closed=True)
            for h in holes: s.stroke(h, DW, closed=True)
        return m
    def contact(s, cx, cy, rx, ry):
        s.alpha_fill(s.mask_of(ell(cx, cy, rx, ry, 0, 120)), LINE, 38)    # #4A2C1A 15%
    def shadow_of(s, polys, off=(12, 16)):
        m = Image.new('L', s.img.size, 0)
        for p in polys:
            m = ImageChops.lighter(m, s.mask_of(xf(p, off[0], off[1])))
        s.alpha_fill(m, LINE, 38)
    # ---- 保存 ----
    def save_bg(s, path):
        s.img.convert('RGB').resize((s.w, s.h), Image.LANCZOS).save(path)
        return dict(width=s.w, height=s.h)
    def save_part(s, path, margin=3):
        bb = s.img.getchannel('A').getbbox()
        x0 = max(0, bb[0]//S - margin); y0 = max(0, bb[1]//S - margin)
        x1 = min(s.w, -(-bb[2]//S) + margin); y1 = min(s.h, -(-bb[3]//S) + margin)
        im = s.img.crop((x0*S, y0*S, x1*S, y1*S)).resize((x1-x0, y1-y0), Image.LANCZOS)
        im.save(path)
        return dict(width=x1-x0, height=y1-y0, ox=x0, oy=y0)

def rel(info, x, y):
    return [round(x - info['ox'], 1), round(y - info['oy'], 1)]

def parse_out():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out-dir', default='cooking/common/out')
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    return a.out_dir

def write_manifest(out_dir, asset_id, note, variants):
    data = dict(id=asset_id, status='カレー用 本番（3本の基準）', note=note, variants=variants)
    with open(os.path.join(out_dir, asset_id + '.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def variant(info, fname, rgba, **extra):
    d = dict(file=fname, width=info['width'], height=info['height'], rgba=rgba)
    d.update(extra); return d

# 手は全部「斜め上から見た」絵。道具は描かず握る形だけ。左右反転して使ってよい。
def finger_line(a, p0, p1):
    a.stroke(smooth([p0, ((p0[0]+p1[0])/2 + 4, (p0[1]+p1[1])/2), p1], False, 8), DW)

def arm(a, T, w, x0, x1, sleeve_from):
    """局所座標（手首=原点、腕は -x 方向）。T は局所→キャンバス。"""
    a.shape(T(capsule((x0, 0), (x1, 0), w)), SKIN, dark(SKIN), off=(8, 8))
    sl = T(rrect(sleeve_from-190, -(w/2+18), sleeve_from, (w/2+18), 22))
    a.shape(sl, WHITE, dark(WHITE), off=(10, 9), hl=None)
    a.stroke(T([(sleeve_from-38, -(w/2+10)), (sleeve_from-38, (w/2+10))]), DW)

def cat_hand(out):
    a = Art(1800, 1100)
    T = lambda p: xf(p, 900, 560, 10)
    a.contact(930, 700, 230, 30)
    arm(a, T, 112, -60, -330, -250)
    a.shape(T(capsule((20, 80), (95, 112), 46)), SKIN, dark(SKIN), off=(6, 6))            # 親指（下に隠れる）
    a.shape(T(ell(40, 0, 100, 96, 0)), SKIN, dark(SKIN), off=(12, 12), hl=(870, 500, 26, 9, -30))   # 手の甲
    fs = [(112, -78, 188, -72, 50), (122, -26, 208, -22, 54), (118, 28, 200, 30, 52), (104, 78, 168, 84, 44)]
    for (x0, y0, x1, y1, w) in fs:                                                           # 丸めた指（先を曲げる）
        a.shape(T(capsule((x0, y0), (x1, y1), w)), SKIN, dark(SKIN), off=(8, 8))
        finger_line(a, T([((x0+x1)/2-8, y0-w*0.3)])[0], T([((x0+x1)/2-4, y1+w*0.3)])[0])
    info = a.save_part(f'{out}/C-HAND_cat_hand.png')
    tip = T([(200, 0)])[0]
    return variant(info, 'C-HAND_cat_hand.png', True, press_point=rel(info, *tip),
                   note='左手。指先を丸めて食材を押さえる（指先が右を向く）。press_point=指の先端の中央。腕は左下へ伸びる。')

def fist(a, T):
    a.shape(T(capsule((0, 40), (0, 220), 120)), SKIN, dark(SKIN), off=(8, 8))        # 腕（下へ）
    sl = T(rrect(-82, 150, 82, 330, 22))
    a.shape(sl, WHITE, dark(WHITE), off=(10, 9))
    a.stroke(T([(-74, 188), (74, 188)]), DW)
    a.shape(T(ell(0, 0, 100, 84)), SKIN, dark(SKIN), off=(12, 12), hl=(0, 0, 0, 0, 0) if False else None)
    for x in (-66, -22, 22, 66):                                                       # 握った4本の指
        a.shape(T(capsule((x, 10), (x, -52), 42)), SKIN, dark(SKIN), off=(6, 6))
    a.shape(T(capsule((96, 30), (112, -40), 44)), SKIN, dark(SKIN), off=(6, 6))       # 親指

def pot_grip(out):
    a = Art(1500, 1000)
    T = lambda p: xf(p, 750, 450, 0)
    a.contact(760, 500, 140, 22)
    fist(a, T)
    a.hilite(*T([(-60, -20)])[0], 12, 6, -30)
    info = a.save_part(f'{out}/C-HAND_pot_grip.png')
    return variant(info, 'C-HAND_pot_grip.png', True, grip_point=rel(info, 750, 410),
                   note='鍋の持ち手（左右に伸びる棒）を上から握る右手。grip_point=握りの中心（持ち手の棒をここに通す）。腕は下へ。')

def ladle_grip(out):
    a = Art(1500, 1000)
    T = lambda p: xf(p, 750, 450, 32)
    a.contact(760, 500, 150, 22)
    fist(a, T)
    info = a.save_part(f'{out}/C-HAND_ladle_grip.png')
    gp = T([(0, -10)])[0]
    return variant(info, 'C-HAND_ladle_grip.png', True, grip_point=rel(info, *gp),
                   note='木べら・お玉の柄を握る手（道具は描かない）。柄は右上〜左下の斜めに通る。腕は左下へ。')

def pinch(a, T, gap, others=True):
    """つまむ手。局所座標: つまむ点=原点、手は -x 側。上=人差し指、下=親指。"""
    h = gap/2
    a.shape(T(capsule((-250, 0), (-480, 0), 112)), SKIN, dark(SKIN), off=(8, 8))
    sl = T(rrect(-680, -76, -470, 76, 22))
    a.shape(sl, WHITE, dark(WHITE), off=(10, 9))
    a.stroke(T([(-512, -68), (-512, 68)]), DW)
    if others:
        for (x0, y0, x1, y1, w) in [(-170, 62, -92, 108, 42), (-190, 30, -120, 76, 42), (-200, 100, -140, 140, 36)]:
            a.shape(T(capsule((x0, y0 + h*0.3), (x1, y1 + h*0.3), w)), SKIN, dark(SKIN), off=(5, 5))
    a.shape(T(capsule((-190, 44), (-12, h+6), 46)), SKIN, dark(SKIN), off=(6, 6))       # 親指（下）
    a.shape(T(capsule((-190, -44), (-12, -h-6), 44)), SKIN, dark(SKIN), off=(6, 6))     # 人差し指（上）
    a.shape(T(ell(-200, 0, 100, 88)), SKIN, dark(SKIN), off=(12, 12))                      # 手の甲（指のつけ根を隠す）

def chopsticks_grip(out):
    a = Art(1800, 1100)
    T = lambda p: xf(p, 1000, 560, -28)
    a.contact(900, 700, 230, 28)
    pinch(a, T, 40)
    a.hilite(*T([(-215, -40)])[0], 22, 8, -50)
    info = a.save_part(f'{out}/C-HAND_chopsticks_grip.png')
    return variant(info, 'C-HAND_chopsticks_grip.png', True, grip_point=rel(info, 1000, 560),
                   note='菜箸を持つ手（箸は描かない）。grip_point=指先がつまむ点。箸は左下→右上へ斜めに通る。腕は左下へ。')

def knob_turn(out):
    a = Art(1800, 1100)
    T = lambda p: xf(p, 800, 560, 14, -1, 1)           # 右から手を伸ばす（左右反転）
    a.contact(900, 700, 230, 28)
    pinch(a, T, 124, others=True)
    info = a.save_part(f'{out}/C-HAND_knob_turn.png')
    return variant(info, 'C-HAND_knob_turn.png', True, grip_point=rel(info, 800, 560),
                   note='つまみを回す手。grip_point=つまみの中心。人差し指と親指の間（約124px）につまみ（直径約92px）が入る。右から手を伸ばす向き。')

def main():
    out = parse_out()
    v = {'cat_hand': cat_hand(out), 'pot_grip': pot_grip(out), 'chopsticks_grip': chopsticks_grip(out),
         'ladle_grip': ladle_grip(out), 'knob_turn': knob_turn(out)}
    write_manifest(out, 'C-HAND', '肌 #F5CBA7。道具は描かず握る形だけ。基準点は PNG 内の座標。腕の先は白い袖口で終わる。', v)

if __name__ == '__main__':
    main()
