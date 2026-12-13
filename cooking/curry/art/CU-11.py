#!/usr/bin/env python3
"""CU-11 鍋いっぱいのカレー（真上）。C-POT_top の中身（contents_ellipse 中心 246）に重ねる透明RGBA（1920x1080、鍋の中心(960,445)）。
カレー #A0622D・じゃがいも・にんじん・豚肉。標準ライブラリ＋Pillow。描き方ルール v1。"""
import math, os, sys
from PIL import Image, ImageDraw, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
COMMON = os.path.normpath(os.path.join(HERE, '..', '..', 'common', 'out'))
S = 2
W, H = 1920, 1080
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def dark(c, k=0.85): return tuple(int(round(v * k)) for v in c)
LINE = hexc('4A2C1A'); WHITE = (255, 255, 255)
RICE = WHITE; RICE_SH = hexc('EDE6D6'); CURRY = hexc('A0622D'); BROTH = hexc('C98A4B')
POTATO = hexc('E8C77A'); CARROT = hexc('F08A3C'); PORK = hexc('8A5A44')
STEEL = hexc('9AA5B1'); GREEN = hexc('6BAF5B')
LW, DW = 6, 3

img = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0))
SC = 1.0
TX = lambda p: p            # 座標変換（1920座標）

def set_transform(scale, fixed_from, fixed_to):
    global SC, TX
    SC = scale
    TX = lambda p: (fixed_to[0] + (p[0]-fixed_from[0])*scale, fixed_to[1] + (p[1]-fixed_from[1])*scale)

def P(p):
    q = TX(p); return (q[0]*S, q[1]*S)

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
    """単色塗り＋右下の影1段（同色を15%暗く）＋左上の白60%ハイライト＋主線。"""
    m = mask_of(pts)
    solid(m, fill)
    ox, oy = int(off[0]*S*SC), int(off[1]*S*SC)
    sh = ImageChops.subtract(m, ImageChops.offset(m, -ox, -oy))
    sh = ImageChops.multiply(sh, m)
    solid(sh, shade)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    if hl:
        hx = x0 + (x1-x0)*hl_frac[0]; hy = y0 + (y1-y0)*hl_frac[1]
        hm = Image.new('L', img.size, 0)
        hw, hh = (x1-x0)*hl_size[0], (y1-y0)*hl_size[1]
        ImageDraw.Draw(hm).ellipse((P((hx-hw, hy-hh)), P((hx+hw, hy+hh))), fill=255)
        hm = ImageChops.multiply(hm, m)
        alpha_fill(hm, WHITE, 153)
    stroke(pts, line_w, closed=True)

def contact_shadow(cx, cy, rx, ry):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).ellipse((P((cx-rx, cy-ry)), P((cx+rx, cy+ry))), fill=255)
    alpha_fill(m, LINE, 38)

def capsule(p0, p1, w0, w1, n=16):
    """p0〜p1 の太さ w0→w1 の丸端の棒（ポリゴン）。"""
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]; L = math.hypot(dx, dy); ux, uy = dx/L, dy/L
    nx, ny = -uy, ux
    a0 = math.atan2(ny, nx)
    pts = []
    for i in range(n+1):          # p1 側の丸
        a = a0 - math.pi*i/n
        pts.append((p1[0] + math.cos(a)*w1/2, p1[1] + math.sin(a)*w1/2))
    for i in range(n+1):          # p0 側の丸
        a = a0 + math.pi - math.pi*i/n
        pts.append((p0[0] + math.cos(a)*w0/2, p0[1] + math.sin(a)*w0/2))
    return pts

def load(name):
    return Image.open(os.path.join(COMMON, name)).convert('RGBA')

def paste_common(canvas, name, anchor_xy, anchor_in_img, scale=1.0, flip=False):
    im = load(name)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if scale != 1.0:
        im = im.resize((round(im.width*scale), round(im.height*scale)), Image.LANCZOS)
    x = round(anchor_xy[0] - anchor_in_img[0]*scale); y = round(anchor_xy[1] - anchor_in_img[1]*scale)
    canvas.alpha_composite(im, (x, y))

def finish(path):
    out = img.resize((W, H), Image.LANCZOS)
    out.save(path)
    bb = out.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
    print(path, 'bbox', bb)

CX, CY = 960, 445          # C-BG-STOVE-TOP の pot_center（C-POT_top の anchor を重ねる位置）

def main():
    # カレーの面（鍋の内側の円 r=246 より少し小さく。縁の内側に鍋の肌が細く残る）
    surf = ell_pts(CX, CY, 236, 236, 0, 160)
    shape(surf, CURRY, dark(CURRY), hl=False, off=(16, 14))
    # 煮汁のつや（#C98A4B の小さな楕円。線なし）
    for (dx, dy, rx, ry, rot) in ((-150, -120, 34, 10, -35), (160, -40, 30, 9, 70), (-30, 150, 36, 10, 10),
                                  (120, 120, 28, 8, -40), (-185, 70, 24, 8, 80), (40, -185, 30, 9, 5), (-60, -45, 22, 7, 20)):
        m = mask_of(ell_pts(CX+dx, CY+dy, rx, ry, rot, 40)); solid(m, BROTH)
    # 面全体の左上ハイライト
    hm = Image.new('L', img.size, 0)
    ImageDraw.Draw(hm).ellipse((P((CX-190, CY-175)), P((CX-130, CY-145))), fill=255)
    alpha_fill(hm, WHITE, 153)

    items = []
    # (種類, dx, dy, 大きさ, 回転/位相)
    for dx, dy, r, rot, ph in ((-95, -75, 1.0, -12, 0.0), (115, -85, 1.0, 14, 1.7), (155, 60, 0.95, -20, 3.1),
                               (10, 100, 1.0, 8, 4.4), (-165, 20, 0.9, 25, 5.0)):
        items.append(('potato', dx, dy, r, rot, ph))
    for dx, dy in ((10, -135), (-10, -20), (-80, 85), (80, -165)):
        items.append(('carrot', dx, dy, 1.0, -8, 0))
    for dx, dy, rot, ph in ((-150, -40, 20, 0.6), (65, 10, -15, 2.4), (105, 130, 10, 1.1), (-60, -150, -25, 3.3)):
        items.append(('pork', dx, dy, 1.0, rot, ph))
    items.sort(key=lambda t: t[2])
    for kind, dx, dy, r, rot, ph in items:
        x, y = CX+dx, CY+dy
        if kind == 'potato':
            pts = blob(x, y, 50*r, 40*r, (0.07, 0.05), rot, ph)
            contact_shadow(x+5, y+6, 44*r, 34*r)
            shape(pts, POTATO, dark(POTATO), off=(10, 9), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
            stroke(smooth([(x-16, y+6), (x-4, y+14), (x+12, y+10)], False), DW)
        elif kind == 'carrot':
            pts = ell_pts(x, y, 38, 38, 0, 90)
            contact_shadow(x+5, y+6, 33, 31)
            shape(pts, CARROT, dark(CARROT), off=(9, 8), hl_frac=(0.28, 0.25), hl_size=(0.15, 0.10))
            stroke(ell_pts(x+2, y+2, 17, 17, 0, 60), DW, closed=True)
        else:
            pts = blob(x, y, 50, 32, (0.09, 0.06), rot, ph)
            contact_shadow(x+5, y+6, 42, 25)
            shape(pts, PORK, dark(PORK), off=(10, 8), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
            stroke(smooth([(x-20, y-2), (x, y-8), (x+18, y+2)], False), DW)
    # 小さな泡
    for dx, dy, r in ((-120, -150, 9), (140, -140, 7), (-30, 40, 8), (-170, 120, 7), (150, 150, 8)):
        stroke(ell_pts(CX+dx, CY+dy, r, r, 0, 30), DW, closed=True)
        m = mask_of(ell_pts(CX+dx-2, CY+dy-2, r*0.35, r*0.25, 0, 20)); alpha_fill(m, WHITE, 153)
    finish(os.path.join(HERE, 'out', 'CU-11.png'))

if __name__ == '__main__':
    main()
