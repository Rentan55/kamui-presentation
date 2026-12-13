#!/usr/bin/env python3
"""CU-21 材料カード（図版・不透明RGB 1920x1080）。唯一文字を入れる図版。
使い方: python3 CU-21.py --font /usr/share/fonts/opentype/ipafont-gothic/ipag.ttf [--out out/CU-21.png]
カードは x300-1620・y210-750（左上の数値枠 x96-656・y54-194 と重ならない）。"""
import argparse, math
from PIL import Image, ImageDraw, ImageFont, ImageChops
S = 2                      # 1920座標 -> 3840
W, H = 1920, 1080
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def dark(c, k=0.85): return tuple(int(round(v * k)) for v in c)
BG = hexc('FFF8EC'); LINE = hexc('4A2C1A'); WHITE = (255, 255, 255)
RICE = WHITE; RICE_SH = hexc('EDE6D6'); CURRY = hexc('A0622D')
POTATO = hexc('E8C77A'); CARROT = hexc('F08A3C'); PORK = hexc('8A5A44')
PLATE = WHITE; SPOON = hexc('9AA5B1'); GREEN = hexc('6BAF5B')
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

def main():
    global img
    ap = argparse.ArgumentParser(); ap.add_argument('--font', required=True); ap.add_argument('--out', default='out/CU-21.png'); a = ap.parse_args()
    img = Image.new('RGBA', (W*S, H*S), BG + (255,))
    X0, Y0, X1, Y1 = 300, 210, 1620, 750
    PAPER = hexc('FFF1D6')
    card = rrect(X0, Y0, X1, Y1, 28)
    contact_shadow((X0+X1)/2+8, Y1+6, 640, 14)
    shape(card, PAPER, dark(PAPER, 0.93), hl=False, off=(14, 12))
    f = lambda px: ImageFont.truetype(a.font, px*S)
    d = ImageDraw.Draw(img)
    def txt(x, y, s, size, anchor='lm'):
        ImageDraw.Draw(img).text((x*S, y*S), s, font=f(size), fill=LINE + (255,), anchor=anchor)
    # 見出し
    txt(344, 252, '材料（2人分）', 44)
    stroke([(344, 282), (700, 282)], 5, color=hexc('FFD54A'))
    # 列見出しの帯
    band = rrect(330, 296, 1590, 340, 14); solid(mask_of(band), ONION); stroke(band, DW, closed=True)
    CN, CA, CB = 430, 720, 1070
    for x, s in ((CN, '材料'), (CA, '分量'), (CB, '備考')): txt(x, 318, s, 28)
    rows = [('pork', '豚こま切れ肉', '約125g', ''),
            ('onion', '玉ねぎ', '1/2個（約100g）', 'くし形切り'),
            ('carrot', 'にんじん', '1/4本（約50g）', '乱切り'),
            ('potato', 'じゃがいも', '1個（約150g）', '一口大・水にさらす'),
            ('rice', 'ご飯', '2皿分', '炊いておく')]
    seasoning = [('oil', 'サラダ油', '大さじ1/2', ''), ('water', '水・カレールウ', '2皿分', '箱の表示どおり')]
    def icon(kind, cx, cy):
        k = 0.42
        if kind == 'pork': pork(cx, cy, 24, 15, -10, 0.6, k)
        elif kind == 'onion': onion(cx, cy, 22, k)
        elif kind == 'carrot': carrot(cx, cy, 52, 18, 20, k)
        elif kind == 'potato': potato(cx, cy, 22, 18, -10, 1.7, k)
        elif kind == 'rice':
            bowl = smooth([(cx-24, cy-4), (cx+24, cy-4), (cx+18, cy+16), (cx-18, cy+16)], True, 8)
            mound = ell_pts(cx, cy-6, 22, 13)
            shape(mound, RICE, RICE_SH, off=(4, 3), line_w=2.5, hl_frac=(0.3, 0.3), hl_size=(0.12, 0.1))
            shape(bowl, hexc('D9534F'), dark(hexc('D9534F')), hl=False, off=(4, 3), line_w=2.5)
        elif kind == 'oil':
            body = rrect(cx-11, cy-8, cx+11, cy+18, 7); neck = rrect(cx-5, cy-20, cx+5, cy-6, 3)
            shape(neck, hexc('FFD54A'), dark(hexc('FFD54A')), hl=False, off=(3, 2), line_w=2.5)
            shape(body, hexc('FFD54A'), dark(hexc('FFD54A')), off=(4, 3), line_w=2.5, hl_frac=(0.3, 0.3), hl_size=(0.2, 0.1))
        elif kind == 'water':
            drop = smooth([(cx, cy-20), (cx+12, cy+2), (cx+8, cy+16), (cx-8, cy+16), (cx-12, cy+2)], True, 8)
            shape(drop, hexc('CFE8F3'), dark(hexc('CFE8F3')), off=(4, 3), line_w=2.5, hl_frac=(0.35, 0.5), hl_size=(0.12, 0.1))
    y = 340; RH = 50
    for i, (ic, n, am, nt) in enumerate(rows):
        cy = y + RH/2
        icon(ic, 372, cy); txt(CN, cy, n, 30); txt(CA, cy, am, 30); txt(CB, cy, nt, 30)
        y += RH
        stroke([(340, y), (1580, y)], 2, color=hexc('E6CFA8'))
    chip = rrect(330, y+6, 470, y+44, 14); solid(mask_of(chip), hexc('FFD54A')); stroke(chip, DW, closed=True)
    txt(400, y+25, '調味料', 26, 'mm')
    y += 48
    for (ic, n, am, nt) in seasoning:
        cy = y + RH/2
        icon(ic, 372, cy); txt(CN, cy, n, 30); txt(CA, cy, am, 30); txt(CB, cy, nt, 30)
        y += RH
        if ic == 'oil': stroke([(340, y), (1580, y)], 2, color=hexc('E6CFA8'))
    print('rows end y =', y)
    stroke(card, LW, closed=True)
    img.convert('RGB').resize((W, H), Image.LANCZOS).save(a.out)

if __name__ == '__main__':
    main()
