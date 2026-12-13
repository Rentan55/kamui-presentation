#!/usr/bin/env python3
"""cut_03 材料（まな板＋豚肉・玉ねぎ・にんじん・じゃがいも・ルウ・計量カップ）1920x1080 RGB・文字なし
標準ライブラリ＋Pillow のみ・1本で完結。使い方: python3 cut_03_standalone.py [--font ipag.ttf] --out cut_03.png
乱数はシード2026固定（実際には乱数は使わない）。"""
import argparse, math, random
from PIL import Image, ImageDraw, ImageFont, ImageChops
random.seed(2026)
S = 2                      # 1920座標 -> 3840
W, H = 1920, 1080
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def dark(c, k=0.85): return tuple(int(round(v * k)) for v in c)
BG = hexc('FFF8EC'); LINE = hexc('4A2C1A'); WHITE = (255, 255, 255)
RICE = WHITE; RICE_SH = hexc('EDE6D6'); CURRY = hexc('A0622D')
POTATO = hexc('E8C77A'); CARROT = hexc('F08A3C'); PORK = hexc('8A5A44')
BOARD = hexc('D9B48A'); PLATE = WHITE; SPOON = hexc('9AA5B1'); GREEN = hexc('6BAF5B')
LW, DW = 6, 3              # 主線・細部（1920座標）

img = Image.new("RGBA", (W*S, H*S), (0, 0, 0, 0))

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

def mask_of(pts):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).polygon([P(p) for p in pts], fill=255)
    return m

def stroke(pts, w=LW, color=LINE, closed=False):
    d = ImageDraw.Draw(img)
    q = [P(p) for p in pts]
    if closed: q = q + [q[0]]
    d.line(q, fill=color + (255,), width=int(w*S), joint='curve')
    r = w*S/2
    for x, y in (q if len(q) < 400 else q[::2] + [q[-1]]):   # 端点・折れ点に丸
        d.ellipse((x-r, y-r, x+r, y+r), fill=color + (255,))

def alpha_fill(mask, color, alpha):
    global img
    layer = Image.new('RGBA', img.size, color + (0,))
    a = mask.point(lambda v: int(v*alpha/255*1) if alpha else 0)
    layer.putalpha(a)
    img = Image.alpha_composite(img, layer)

def solid(mask, color):
    global img
    layer = Image.new('RGBA', img.size, color + (255,)); layer.putalpha(mask)
    img = Image.alpha_composite(img, layer)

def shape(pts, fill, shade, hl=True, off=(14, 12), line_w=LW, hl_frac=(0.30, 0.28), hl_size=(0.16, 0.08)):
    """単色塗り＋右下の影1段＋左上のハイライト＋主線。"""
    m = mask_of(pts)
    solid(m, fill)
    sh = ImageChops.subtract(m, ImageChops.offset(m, -off[0]*S, -off[1]*S))   # 右下の三日月
    sh = ImageChops.multiply(sh, m)
    solid(sh, shade)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    if hl:
        hx = x0 + (x1-x0)*hl_frac[0]; hy = y0 + (y1-y0)*hl_frac[1]
        hm = Image.new('L', img.size, 0)
        hw, hh = (x1-x0)*hl_size[0], (y1-y0)*hl_size[1]
        ImageDraw.Draw(hm).ellipse((P((hx-hw, hy-hh)), P((hx+hw, hy+hh))), fill=255)
        hm = ImageChops.multiply(hm, ImageChops.offset(m, 0, 0))
        alpha_fill(hm, WHITE, 153)   # 60%
    stroke(pts, line_w, closed=True)

def contact_shadow(cx, cy, rx, ry):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).ellipse((P((cx-rx, cy-ry)), P((cx+rx, cy+ry))), fill=255)
    alpha_fill(m, LINE, 38)   # 15%

PORK_RAW = hexc('B5523B'); ONION = hexc('F3E3C3'); ONION_CUT = hexc('FFF6E0')
def I(v): return int(round(v))
def rp(cx, cy, dx, dy, rot):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return (cx + dx*c - dy*s, cy + dx*s + dy*c)
def rrect(x0, y0, x1, y1, r, rot=0, n=10):
    cx, cy = (x0+x1)/2, (y0+y1)/2; pts = []
    for (qx, qy, a0) in ((x1-r, y0+r, -90), (x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180)):
        for i in range(n+1):
            a = math.radians(a0 + 90*i/n); pts.append((qx + r*math.cos(a), qy + r*math.sin(a)))
    return [rp(cx, cy, x-cx, y-cy, rot) for x, y in pts]
def lw(k, base=LW): return max(2, base*k)

def pork(cx, cy, rx, ry, rot, ph, k=1.0):
    pts = blob(cx, cy, rx, ry, (0.13, 0.09), rot, ph)
    contact_shadow(cx+4*k, cy+ry+3*k, rx*0.8, 8*k)
    shape(pts, PORK_RAW, dark(PORK_RAW), off=(I(10*k), I(8*k)), line_w=lw(k), hl_frac=(0.30, 0.28), hl_size=(0.14, 0.09))
    for (a, b) in (((-0.45, -0.1), (0.1, -0.3)), ((-0.1, 0.25), (0.5, 0.05))):
        p0 = rp(cx, cy, a[0]*rx, a[1]*ry, rot); p1 = rp(cx, cy, b[0]*rx, b[1]*ry, rot)
        pm = rp(cx, cy, (a[0]+b[0])/2*rx, ((a[1]+b[1])/2-0.12)*ry, rot)
        stroke(smooth([p0, pm, p1], False), lw(k, DW))

def onion(cx, cy, r, k=1.0):
    contact_shadow(cx+4*k, cy+r*0.8+4*k, r*0.85, 10*k)
    pts = blob(cx, cy, r, r*0.88, (0.03, 0.03), -10, 0.5)
    shape(pts, ONION, dark(ONION), off=(I(12*k), I(10*k)), line_w=lw(k), hl_frac=(0.25, 0.22), hl_size=(0.12, 0.08))
    inner = ell_pts(cx-2*k, cy-2*k, r*0.78, r*0.66, -10)
    m = mask_of(inner); solid(m, ONION_CUT); stroke(inner, lw(k, DW), closed=True)
    for f in (0.55, 0.32):
        stroke(ell_pts(cx-2*k, cy-2*k, r*0.78*f, r*0.66*f, -10), lw(k, DW), closed=True)
    # 根の小さなひげ
    stroke(smooth([(cx+r*0.82, cy+r*0.30), (cx+r*0.98, cy+r*0.36), (cx+r*1.08, cy+r*0.46)], False), lw(k, DW))

def carrot(cx, cy, L, wd, rot, k=1.0):
    pts = []
    n = 12
    for i in range(n+1):                       # 上辺（根元→先）
        t = i/n; pts.append((-L/2 + L*t, -wd/2*(1-0.78*t**1.3)))
    for i in range(n+1):                       # 下辺（先→根元）
        t = 1 - i/n; pts.append((-L/2 + L*t, wd/2*(1-0.78*t**1.3)))
    pts = smooth([rp(cx, cy, x, y, rot) for x, y in pts[::2]], True, 8)
    contact_shadow(cx+4*k, cy+wd*0.55+3*k, L*0.45, 9*k)
    shape(pts, CARROT, dark(CARROT), off=(I(10*k), I(8*k)), line_w=lw(k), hl_frac=(0.35, 0.28), hl_size=(0.12, 0.08))
    cut = ell_pts(*rp(cx, cy, -L/2+wd*0.12, 0, rot), wd*0.16, wd*0.5, rot)
    m = mask_of(cut); solid(m, CARROT); stroke(cut, lw(k, DW), closed=True)
    stroke(ell_pts(*rp(cx, cy, -L/2+wd*0.12, 0, rot), wd*0.07, wd*0.24, rot), lw(k, DW), closed=True)
    for (a, b) in ((0.0, 0.18), (0.22, 0.12)):
        p0 = rp(cx, cy, -L*0.1+L*a, wd*0.1, rot); p1 = rp(cx, cy, -L*0.1+L*a+L*0.12, wd*0.1+b*wd*0.1, rot)
        stroke([p0, p1], lw(k, DW))

def potato(cx, cy, rx, ry, rot, ph, k=1.0):
    pts = blob(cx, cy, rx, ry, (0.07, 0.05), rot, ph)
    contact_shadow(cx+4*k, cy+ry+2*k, rx*0.8, 9*k)
    shape(pts, POTATO, dark(POTATO), off=(I(11*k), I(9*k)), line_w=lw(k), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
    for (dx, dy) in ((-0.35, 0.15), (0.2, 0.35), (0.42, -0.2)):
        p = rp(cx, cy, dx*rx, dy*ry, rot)
        stroke([(p[0]-6*k, p[1]), (p[0]+6*k, p[1]+2*k)], lw(k, DW))

def cup(cx, cy, r):
    contact_shadow(cx+6, cy+r*0.85, r*1.1, 14)
    handle = rrect(cx+r*0.8, cy-16, cx+r*1.75, cy+16, 14, -6)
    shape(handle, WHITE, dark(WHITE, 0.9), hl=False, off=(6, 5))
    hole = rrect(cx+r*1.1, cy-4, cx+r*1.5, cy+5, 4, -6)
    solid(mask_of(hole), BG); stroke(hole, DW, closed=True)
    rim = ell_pts(cx, cy, r, r)
    shape(rim, WHITE, dark(WHITE, 0.9), off=(12, 10), hl_frac=(0.25, 0.22), hl_size=(0.10, 0.07))
    wat = ell_pts(cx, cy, r*0.82, r*0.82)
    WATER = hexc('CFE8F3')
    solid(mask_of(wat), WATER)
    sh = ImageChops.subtract(mask_of(wat), ImageChops.offset(mask_of(wat), -8*S, -7*S))
    solid(sh, dark(WATER)); stroke(wat, DW, closed=True)
    for a in (150, 180, 210):                                 # 目盛り（線だけ）
        x0, y0 = cx + r*0.82*math.cos(math.radians(a)), cy + r*0.82*math.sin(math.radians(a))
        x1, y1 = cx + r*0.64*math.cos(math.radians(a)), cy + r*0.64*math.sin(math.radians(a))
        stroke([(x0, y0), (x1, y1)], DW)
    hm = Image.new('L', img.size, 0)
    ImageDraw.Draw(hm).ellipse((P((cx-r*0.55, cy-r*0.55)), P((cx-r*0.28, cy-r*0.38))), fill=255)
    alpha_fill(hm, WHITE, 153)

def roux(cx, cy):
    contact_shadow(cx+6, cy+78, 120, 12)
    box = rrect(cx-110, cy-70, cx+110, cy+70, 14, -5)
    BOXC = hexc('D9534F')
    shape(box, BOXC, dark(BOXC), off=(14, 12), hl_frac=(0.15, 0.18), hl_size=(0.08, 0.07))
    band = rrect(cx-110, cy-18, cx+110, cy+18, 2, -5)
    solid(mask_of(band) , WHITE); 
    stroke([rp(cx, cy, -110, -18, -5), rp(cx, cy, 110, -18, -5)], DW); stroke([rp(cx, cy, -110, 18, -5), rp(cx, cy, 110, 18, -5)], DW)
    stroke(box, LW, closed=True)
    # 割ったルウのかけら（2皿分）
    for (dx, dy, rot) in ((150, 40, 12), (205, 70, -8)):
        px, py = rp(cx, cy, dx, dy, -5)
        ch = rrect(px-30, py-20, px+30, py+20, 8, rot)
        contact_shadow(px+3, py+22, 30, 6)
        shape(ch, CURRY, dark(CURRY), off=(8, 6), hl_frac=(0.28, 0.25), hl_size=(0.14, 0.10))
        stroke([rp(px, py, -8, -6, rot), rp(px, py, 14, -6, rot)], DW)

# ---- まな板の背景（C-BG-BOARD）----
def arc(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx*math.cos(math.radians(a0 + (a1-a0)*i/n)),
             cy + ry*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]
def ell(cx, cy, rx, ry, rot=0, n=160):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(cx + rx*math.cos(2*math.pi*i/n)*c - ry*math.sin(2*math.pi*i/n)*s,
             cy + rx*math.cos(2*math.pi*i/n)*s + ry*math.sin(2*math.pi*i/n)*c) for i in range(n)]
def brrect(x0, y0, x1, y1, r):
    return (arc(x1-r, y0+r, r, r, -90, 0) + arc(x1-r, y1-r, r, r, 0, 90) +
            arc(x0+r, y1-r, r, r, 90, 180) + arc(x0+r, y0+r, r, r, 180, 270))
def xf(pts, tx=0, ty=0, ang=0, sx=1, sy=1):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    out = []
    for x, y in pts:
        x *= sx; y *= sy
        out.append((x*c - y*s + tx, x*s + y*c + ty))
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

def board_bg():
    a = Art(1920, 1080, BG)
    x0, y0, x1, y1 = 360, 150, 1560, 750
    board = brrect(x0, y0, x1, y1, 64)
    a.shadow_of([board], off=(12, 10))
    a.shape(board, BOARD, dark(BOARD), hl=(430, 215, 46, 16, -20), off=(26, 22))
    gc = dark(BOARD, 0.85)
    for pts in ([(470, 250), (700, 238), (980, 252), (1230, 240)],
                [(560, 330), (820, 344), (1100, 330), (1400, 346)],
                [(420, 450), (640, 440), (900, 456), (1150, 444)],
                [(900, 560), (1150, 548), (1380, 562), (1500, 552)],
                [(480, 640), (760, 652), (1010, 638)],
                [(1150, 660), (1300, 672), (1450, 660)]):
        a.stroke(smooth(pts, False), DW, gc)
    hole = ell(1476, 232, 26, 26, 0, 60)
    a.solid(a.mask_of(hole), BG); a.stroke(hole, DW, closed=True)
    return a.img.convert('RGB').resize((1920, 1080), Image.LANCZOS).convert('RGBA')

def main():
    global img
    ap = argparse.ArgumentParser(); ap.add_argument('--font'); ap.add_argument('--out', default='cut_03.png'); a = ap.parse_args()
    bg = board_bg()
    pork(600, 460, 86, 40, -14, 0.6); pork(700, 530, 78, 36, 10, 2.1)
    pork(585, 560, 70, 33, 6, 3.4); pork(690, 420, 70, 32, 18, 4.6)
    onion(900, 330, 92)
    carrot(1140, 305, 250, 76, 18)
    potato(1290, 430, 82, 66, -10, 1.7)
    roux(950, 555)
    cup(1285, 585, 70)
    top = img.resize((W, H), Image.LANCZOS)
    Image.alpha_composite(bg, top).convert('RGB').save(a.out)

if __name__ == '__main__':
    main()
