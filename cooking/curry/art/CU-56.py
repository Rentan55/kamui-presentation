#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ---- 共通ヘルパー（このファイル単体で動く。他の自作ファイルは import しない）----
import math, random, os, sys
from PIL import Image, ImageDraw, ImageChops, PngImagePlugin

S = 2                      # 2倍で描いて LANCZOS 縮小
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def dark(c, k=0.85): return tuple(int(round(v * k)) for v in c)
def mix(a, b, t): return tuple(int(round(a[i]*(1-t) + b[i]*t)) for i in range(3))
LINE = hexc('4A2C1A'); WHITE = (255, 255, 255); CREAM = hexc('FFF8EC'); YEL = hexc('FFD54A')
RED = hexc('D9534F'); POTATO = hexc('E8C77A'); ONION = hexc('F3E3C3'); ONION_CUT = hexc('FFF6E0')
CARROT = hexc('F08A3C'); PORK_RAW = hexc('B5523B'); PORK = hexc('8A5A44'); CURRY = hexc('A0622D')
BROTH = hexc('C98A4B'); METAL = hexc('9AA5B1'); WOOD = hexc('D9B48A'); SKIN = hexc('F5CBA7')
ORANGE = hexc('FF7A2F'); SCUM = hexc('9AA5B1'); OIL = mix(YEL, WHITE, 0.45)
WATER = hexc('CDE7F0'); ROUX = hexc('7A4A28')
LW, DW = 6, 3

img = None
_stack = []
def new_canvas(w, h):
    global img
    img = Image.new('RGBA', (w*S, h*S), LINE + (0,))

def P(p): return (p[0]*S, p[1]*S)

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

def ell_pts(cx, cy, rx, ry, rot=0, n=120):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(cx + rx*math.cos(2*math.pi*i/n)*c - ry*math.sin(2*math.pi*i/n)*s,
             cy + rx*math.cos(2*math.pi*i/n)*s + ry*math.sin(2*math.pi*i/n)*c) for i in range(n)]

def blob(cx, cy, rx, ry, wob=(0.06, 0.04), rot=0, ph=0.0, n=14):
    pts = []
    for i in range(n):
        a = 2*math.pi*i/n
        r = 1 + wob[0]*math.sin(3*a+ph) + wob[1]*math.sin(2*a+2*ph)
        pts.append((cx + rx*r*math.cos(a), cy + ry*r*math.sin(a)))
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pts = [(cx+(x-cx)*c-(y-cy)*s, cy+(x-cx)*s+(y-cy)*c) for x, y in pts]
    return smooth(pts)

def xform(pts, x, y, rot=0, sy=1.0, sx=1.0):
    """原点中心の形を、回転 → 縦つぶし → 平行移動。"""
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(x + (px*c - py*s)*sx, y + (px*s + py*c)*sy) for px, py in pts]

def mask_of(pts):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).polygon([P(p) for p in pts], fill=255)
    return m

def ell_mask(cx, cy, rx, ry):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).ellipse((P((cx-rx, cy-ry)), P((cx+rx, cy+ry))), fill=255)
    return m

def stroke(pts, w=LW, color=LINE, closed=False):
    d = ImageDraw.Draw(img)
    q = [P(p) for p in pts]
    if closed: q = q + [q[0]]
    d.line(q, fill=color + (255,), width=int(w*S), joint='curve')
    r = w*S/2
    for x, y in (q if len(q) < 400 else q[::2] + [q[-1]]):
        d.ellipse((x-r, y-r, x+r, y+r), fill=color + (255,))

def alpha_fill(mask, color, alpha):
    global img
    layer = Image.new('RGBA', img.size, color + (0,))
    layer.putalpha(mask.point(lambda v: int(v*alpha/255)))
    img = Image.alpha_composite(img, layer)

def solid(mask, color):
    global img
    layer = Image.new('RGBA', img.size, color + (255,)); layer.putalpha(mask)
    img = Image.alpha_composite(img, layer)

def shape(pts, fill, shade, hl=True, off=(14, 12), line_w=LW, hl_frac=(0.30, 0.28), hl_size=(0.16, 0.08)):
    """単色塗り＋右下の影1段＋左上のハイライト（白60%）＋主線。"""
    m = mask_of(pts)
    solid(m, fill)
    sh = ImageChops.subtract(m, ImageChops.offset(m, -int(off[0]*S), -int(off[1]*S)))
    solid(ImageChops.multiply(sh, m), shade)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    if hl:
        hx = x0 + (x1-x0)*hl_frac[0]; hy = y0 + (y1-y0)*hl_frac[1]
        hm = Image.new('L', img.size, 0)
        hw, hh = (x1-x0)*hl_size[0], (y1-y0)*hl_size[1]
        ImageDraw.Draw(hm).ellipse((P((hx-hw, hy-hh)), P((hx+hw, hy+hh))), fill=255)
        alpha_fill(ImageChops.multiply(hm, m), WHITE, 153)
    if line_w: stroke(pts, line_w, closed=True)

def contact_shadow(cx, cy, rx, ry):
    alpha_fill(ell_mask(cx, cy, rx, ry), LINE, 38)

def drop_shadow(pts, off=(8, 10)):
    alpha_fill(mask_of([(x+off[0], y+off[1]) for x, y in pts]), LINE, 38)

def layer_begin():
    global img
    _stack.append(img); img = Image.new('RGBA', img.size, LINE + (0,))

def layer_end(mask=None):
    global img
    top = img; img = _stack.pop()
    if mask is not None:
        top.putalpha(ImageChops.multiply(top.getchannel('A'), mask))
    img = Image.alpha_composite(img, top)

def finish(name, anchor, rot=0, pad=6):
    """2倍の絵を（必要なら anchor 中心に回して）1倍に縮め、絵の範囲で切り出して out/ に保存。
    anchor は PNG のテキスト情報 'anchor' に切り出し後の座標で入れる。"""
    os.makedirs(OUT, exist_ok=True)
    im = img
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, center=(anchor[0]*S, anchor[1]*S))
    small = im.resize((im.width//S, im.height//S), Image.LANCZOS)
    bb = small.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox()
    x0, y0, x1, y1 = bb[0]-pad, bb[1]-pad, bb[2]+pad, bb[3]+pad
    ax, ay = anchor
    if rot:
        a = math.radians(rot)
        # rotate は center 基準なので anchor は動かない
    small = small.crop((x0, y0, x1, y1))
    info = PngImagePlugin.PngInfo()
    info.add_text('anchor', '%d,%d' % (round(ax-x0), round(ay-y0)))
    path = os.path.join(OUT, name)
    small.save(path, pnginfo=info)
    print('saved', path, small.size, 'anchor', (round(ax-x0), round(ay-y0)))

# ---- 具材 ----
def _lin(a, b, n): return [a + (b-a)*i/(n-1) for i in range(n)]

def crescent_pts(w, span=54, n=12):
    ro, ri = w, w*0.30
    o = [(ro*math.sin(math.radians(a)), -ro*math.cos(math.radians(a)) + ro*0.55) for a in _lin(-span, span, n)]
    i = [(ri*math.sin(math.radians(a)), -ri*math.cos(math.radians(a)) + ro*0.55) for a in _lin(span, -span, n)]
    return smooth(o + i, True, 5)

def draw_onion(x, y, w, rot=0, sy=1.0, shadow=True):
    pts = xform(crescent_pts(w), x, y, rot, sy)
    if shadow: contact_shadow(x+3, y+w*0.55*sy+2, w*0.8, 6*sy+2)
    shape(pts, ONION, dark(ONION), off=(max(3, w*0.12), max(3, w*0.1)), hl_frac=(0.3, 0.3), hl_size=(0.12, 0.1))
    for rr in (0.78, 0.60):   # 玉ねぎの層（くし形の筋）
        mid = [(w*rr*math.sin(math.radians(a)), -w*rr*math.cos(math.radians(a)) + w*0.55) for a in _lin(-34, 34, 9)]
        stroke(xform(mid, x, y, rot, sy), DW, dark(LINE, 1.0) if False else LINE)

def draw_potato(x, y, w, rot=0, sy=1.0, ph=0.0, shadow=True):
    pts = xform(blob(0, 0, w, w*0.8, (0.07, 0.05), 0, ph), x, y, rot, sy)
    if shadow: contact_shadow(x+3, y+w*0.8*sy+2, w*0.8, 6*sy+2)
    shape(pts, POTATO, dark(POTATO), off=(max(3, w*0.2), max(3, w*0.18)), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.1))
    stroke(xform(smooth([(-w*0.3, w*0.1), (-w*0.08, w*0.28), (w*0.24, w*0.2)], False), x, y, rot, sy), DW)

def draw_carrot(x, y, w, rot=0, sy=1.0, shadow=True):
    pts = xform(ell_pts(0, 0, w, w*0.78, 0, 60), x, y, rot, sy)
    if shadow: contact_shadow(x+3, y+w*0.78*sy+2, w*0.8, 6*sy+2)
    shape(pts, CARROT, dark(CARROT), off=(max(3, w*0.2), max(3, w*0.18)), hl_frac=(0.30, 0.25), hl_size=(0.15, 0.1))
    stroke(xform(ell_pts(w*0.06, w*0.06, w*0.45, w*0.35, 0, 40), x, y, rot, sy), DW, closed=True)

def draw_pork(x, y, w, rot=0, sy=1.0, ph=0.0, col=PORK_RAW, shadow=True):
    pts = xform(blob(0, 0, w, w*0.62, (0.09, 0.06), 0, ph), x, y, rot, sy)
    if shadow: contact_shadow(x+3, y+w*0.62*sy+2, w*0.8, 6*sy+2)
    shape(pts, col, dark(col), off=(max(3, w*0.18), max(3, w*0.16)), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.1))
    stroke(xform(smooth([(-w*0.38, -w*0.04), (0, -w*0.16), (w*0.34, w*0.02)], False), x, y, rot, sy), DW)

def draw_bubble(x, y, r, sy=1.0):
    pts = ell_pts(x, y, r, r*sy, 0, 40)
    solid(mask_of(pts), CREAM)
    sh = ImageChops.subtract(mask_of(pts), ImageChops.offset(mask_of(pts), -int(max(2, r*0.2)*S), -int(max(2, r*0.2)*S)))
    solid(ImageChops.multiply(sh, mask_of(pts)), dark(CREAM, 0.88))
    stroke(pts, DW, closed=True)
    alpha_fill(ell_mask(x-r*0.35, y-r*0.35*sy, r*0.22, r*0.14*sy), WHITE, 255)

def draw_dot(x, y, r, col=YEL):
    pts = ell_pts(x, y, r, r, 0, 24)
    solid(mask_of(pts), col); stroke(pts, DW, closed=True)

# 鍋の中身。view='top' は円、'45' は楕円（鍋の口の楕円の中、深さ半分くらいに水面）。
# 戻り値なし。img に描く。アンカーは中身の楕円中心（cx,cy）。
KINDS = ('oil', 'raw', 'brown', 'veg', 'boil', 'calm', 'curry', 'thick')
def contents(view, kind, cx, cy, seed=2026, spatter=True):
    rng = random.Random(seed)
    if view == 'top':
        RX = 238.0; RYp = 238.0; yoff = 0; sy = 1.0; wk = 1.0
        clip = (cx, cy, 241, 241); surf = (cx, cy, 244, 244)
    else:
        RX = 226.0; RYp = 52.0; yoff = 14; sy = 0.58; wk = 0.92
        clip = (cx, cy, 235, 81); surf = (cx, cy+26, 244, 82)
    def at(u, v): return cx + u*RX, cy + yoff + v*RYp
    def wpx(unit): return unit*RX*wk*(1.0 if view == 'top' else 1.0)

    def layout(spec, keep=None):
        placed = list(keep or [])
        out = []
        for (k, unit) in spec:
            best = None
            for _ in range(700):
                a = rng.random()*2*math.pi; rr = math.sqrt(rng.random())*(0.93-unit*0.85)
                u, v = rr*math.cos(a), rr*math.sin(a)
                ok = all(math.hypot(u-pu, v-pv) > (unit+pr)*0.82 for (pu, pv, pr) in placed)
                if ok: best = (u, v); break
            if best is None:
                a = rng.random()*2*math.pi; rr = rng.random()*0.7
                best = (rr*math.cos(a), rr*math.sin(a))
            placed.append((best[0], best[1], unit)); out.append((k, best[0], best[1], unit))
        return out, placed

    layer_begin()
    base = None
    if kind in ('boil', 'calm'): base = BROTH
    if kind in ('curry', 'thick'): base = CURRY
    if base is not None:
        shape(ell_pts(*surf, 0, 90), base, dark(base), hl=False, off=(18, 14), line_w=DW)
    else:
        k = 0.86 if kind != 'oil' else 0.90
        pool = ell_pts(cx, cy + (0 if view == 'top' else 14), RX*k, (RYp*k if view == 'top' else 62), 0, 90)
        shape(pool, OIL, dark(OIL), off=(14, 12), line_w=DW, hl_frac=(0.28, 0.25), hl_size=(0.12, 0.08))

    if kind == 'oil':
        # 油がゆらぐ印（小さな泡と短いゆらぎ線）
        for (u, v, r) in ((-0.30, -0.18, 0.05), (0.22, 0.12, 0.04), (0.05, -0.38, 0.035), (-0.12, 0.30, 0.03)):
            x, y = at(u, v); draw_bubble(x, y, r*RX*wk, sy)
        for (u, v) in ((-0.5, 0.15), (0.35, -0.2), (0.45, 0.35)):
            x, y = at(u, v)
            stroke(smooth([(x-22, y+3*sy), (x-8, y-5*sy), (x+8, y+4*sy), (x+22, y-3*sy)], False), DW)
    pieces = []
    if kind == 'raw':
        pieces = [('onion', 0.25)]*8 + [('pork', 0.23)]*7
    elif kind == 'brown':
        pieces = [('onion', 0.25)]*8 + [('pork_b', 0.23)]*7
    elif kind == 'veg':
        pieces = [('potato', 0.22)]*5 + [('carrot', 0.19)]*5 + [('onion', 0.22)]*5 + [('pork_b', 0.19)]*5
    elif kind in ('boil', 'calm'):
        pieces = [('potato', 0.20)]*4 + [('carrot', 0.17)]*4 + [('onion', 0.19)]*4 + [('pork_b', 0.17)]*4
    elif kind == 'curry':
        pieces = [('potato', 0.20)]*3 + [('carrot', 0.16)]*3 + [('pork_b', 0.17)]*3
    elif kind == 'thick':
        pieces = [('potato', 0.17)]*3 + [('carrot', 0.14)]*3 + [('pork_b', 0.15)]*3
    rng.shuffle(pieces)
    pieces.sort(key=lambda t: -t[1])
    lay, placed = layout(pieces)
    # 奥から手前へ描く
    lay.sort(key=lambda t: t[2])
    for (k, u, v, unit) in lay:
        x, y = at(u, v); w = wpx(unit)
        rot = rng.uniform(-40, 40) if view == 'top' else rng.uniform(-10, 10)
        ph = rng.uniform(0, 6)
        sd = kind in ('boil', 'calm', 'curry', 'thick')
        if k == 'onion': draw_onion(x, y, w*1.15, rot*3 if view == 'top' else rng.uniform(-25, 25), sy, shadow=not sd)
        elif k == 'potato': draw_potato(x, y, w, rot, sy, ph, shadow=not sd)
        elif k == 'carrot': draw_carrot(x, y, w, rot, sy, shadow=not sd)
        elif k == 'pork': draw_pork(x, y, w, rot, sy, ph, PORK_RAW, shadow=not sd)
        elif k == 'pork_b': draw_pork(x, y, w, rot, sy, ph, PORK, shadow=not sd)

    if kind in ('boil', 'calm'):
        nb, rmin, rmax = (18, 0.035, 0.085) if kind == 'boil' else (4, 0.025, 0.04)
        bs = []
        for _ in range(nb):
            for _t in range(60):
                a = rng.random()*2*math.pi; rr = math.sqrt(rng.random())*0.9
                u, v = rr*math.cos(a), rr*math.sin(a); r = rng.uniform(rmin, rmax)
                if all(math.hypot(u-bu, v-bv) > (r+br)*0.9 for (bu, bv, br) in bs) and all(math.hypot(u-pu, v-pv) > pr*0.75+r*0.5 for (pu, pv, pr) in placed): break
            bs.append((u, v, r))
        for (u, v, r) in bs:
            x, y = at(u, v); draw_bubble(x, y, r*RX*(1.0 if view == 'top' else 0.85), sy)
    if kind == 'curry':
        for (u, v, ww, hh) in ((-0.45, -0.52, 0.12, 0.05), (0.55, 0.28, 0.1, 0.04)):
            x, y = at(u, v); alpha_fill(ell_mask(x, y, ww*RX, hh*RYp*(1 if view == 'top' else 0.7)), WHITE, 153)
    if kind == 'thick':
        sc = dark(CURRY, 0.74)
        for rad in (0.78, 0.52, 0.28):
            arc = []
            for a in _lin(30, 300, 40):
                aa = math.radians(a + rad*140)
                arc.append((cx + rad*RX*math.cos(aa), cy + yoff + (rad*RYp*math.sin(aa) if view == 'top' else rad*50*math.sin(aa))))
            stroke(smooth(arc[::3], False, 8), 5, sc)
        for (u, v, ww, hh) in ((-0.5, -0.5, 0.12, 0.05), (0.5, 0.3, 0.10, 0.04), (0.05, 0.62, 0.09, 0.035)):
            x, y = at(u, v); alpha_fill(ell_mask(x, y, ww*RX, hh*RYp*(1 if view == 'top' else 0.7)), WHITE, 153)
    layer_end(ell_mask(*clip))

    if spatter and kind in ('oil', 'raw'):
        # 油はね（小さな点）：口の外にも少し飛ぶ
        sp = ((-0.62, -0.88, 9), (0.20, -1.08, 8), (0.74, -0.70, 10), (1.02, 0.12, 8), (0.88, 0.62, 7),
              (-0.96, 0.30, 9), (-0.30, 0.98, 7), (0.45, 1.05, 8))
        for (u, v, r) in sp:
            if view == 'top': draw_dot(cx+u*RX*1.04, cy+v*RYp*1.04, r)

# ---- この素材の本体 ----
"""CU-56 ざる（水気を切ったじゃがいも入り・水が落ちる線つき）。cut_11 画面左。anchor=ざるの底の中心。
CU-56_empty.png=じゃがいもを移したあとのざる。CU-56_potato.png=じゃがいも1個（鍋へ移動させる用）。"""
def colander(full):
    new_canvas(460, 460)
    cx, rimy = 230, 170
    contact_shadow(cx+8, 352, 118, 14)
    for sx in (-1, 1):   # 持ち手の耳
        ear = ell_pts(cx + sx*158, rimy+4, 22, 15, 0, 40)
        shape(ear, WHITE, dark(WHITE, 0.88), hl=False, off=(3, 3), line_w=LW)
    rim = ell_pts(cx, rimy, 142, 44, 0, 120)
    shape(rim, dark(WHITE, 0.86), dark(WHITE, 0.78), hl=False, off=(8, 6))
    if full:
        spots = [(-80, -30, 50, 0.6), (-20, -52, 52, 1.7), (50, -34, 50, 2.9), (88, -2, 44, 4.0), (-95, 6, 42, 5.1), (0, -8, 54, 0.2)]
        for (dx, dy, w, ph) in spots:
            draw_potato(cx+dx, rimy+dy, w, rot=0 + ph*8, sy=0.95, ph=ph, shadow=False)
    # 前面の本体
    left = (cx-142, rimy); right = (cx+142, rimy)
    arc = [(cx + 142*math.cos(math.radians(a)), rimy + 44*math.sin(math.radians(a))) for a in _lin(0, 180, 30)]
    body_pts = [left, (cx-136, rimy+60), (cx-108, rimy+120), (cx-78, rimy+160), (cx-60, rimy+172)]
    base = [(cx + 62*math.cos(math.radians(a)), rimy+172 + 16*math.sin(math.radians(a))) for a in _lin(180, 0, 12)]
    body_pts2 = [(cx+60, rimy+172), (cx+78, rimy+160), (cx+108, rimy+120), (cx+136, rimy+60), right]
    outline = smooth([left] + body_pts[1:] + base[1:-1] + body_pts2[:-1] + [right], False, 8)
    poly = outline + arc[::1]
    shape(poly, WHITE, dark(WHITE, 0.88), hl=False, off=(18, 10))
    alpha_fill(ell_mask(cx-86, rimy+70, 14, 34), WHITE, 255)
    for (row, ys) in enumerate((68, 104, 138)):
        n = 7 - row
        for i in range(n):
            x = cx + (i - (n-1)/2)*30 + (10 if row % 2 else 0) - 5
            draw_hole = ell_mask(x, rimy+ys, 4.5, 3.5)
            solid(draw_hole, dark(WHITE, 0.55))
    stroke(ell_pts(cx, rimy+172, 62, 16, 0, 60)[:30], DW)
    if full:
        for x in (cx-30, cx+2, cx+34):
            stroke([(x, rimy+188), (x, rimy+216)], 8, LINE); stroke([(x, rimy+188), (x, rimy+216)], 4, WATER)
        for (x, y) in ((cx-30, rimy+232), (cx+34, rimy+238)):
            draw_dot(x, y, 5, WATER)
    finish('CU-56_%s.png' % ('full' if full else 'empty'), (cx, rimy+172))
def main():
    colander(True); colander(False)
    new_canvas(160, 130); draw_potato(80, 65, 48, 12, 0.95, 0.9, shadow=False); finish('CU-56_potato.png', (80, 65))
if __name__ == '__main__': main()
