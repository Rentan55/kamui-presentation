#!/usr/bin/env python3
"""CU-10 完成カレーライス1皿（斜め45度・皿込み）。1920x1080 透明RGBA、皿の中心(960,520)。
標準ライブラリ＋Pillow。共通素材 C-PLATE_curry_45.png を読む。描き方ルール v1。2倍で描いて LANCZOS 縮小。"""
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

PLATE_ANCHOR = (960, 520)      # 皿の中心（1920座標）
set_transform(1.15, (960, 545), PLATE_ANCHOR)   # 試作(cut_01_color)の座標を1.15倍に

def main():
    # --- ご飯（左・こんもり）---
    contact_shadow(770, 590, 190, 22)
    rice = smooth([(590,540),(600,490),(650,445),(730,425),(815,432),(880,465),(925,520),(915,575),(860,608),(760,618),(650,605)])
    shape(rice, RICE, RICE_SH, off=(18, 16), hl_frac=(0.30, 0.25), hl_size=(0.10, 0.06))
    for pts in ([(660,505),(700,480),(745,474)], [(700,560),(755,540),(815,538)], [(790,490),(830,486),(862,504)]):
        stroke(smooth(pts, False), DW)
    for (lx, ly, rot) in ((742, 447, -35), (770, 445, 35)):
        lf = ell_pts(lx, ly, 20, 10, rot)
        shape(lf, GREEN, dark(GREEN), hl=False, off=(4, 3), line_w=DW)

    # --- カレー（右）---
    contact_shadow(1130, 600, 180, 20)
    curry = smooth([(950,545),(965,490),(1020,455),(1100,445),(1190,450),(1260,480),(1295,530),(1280,580),(1220,612),(1130,622),(1030,612),(975,585)])
    shape(curry, CURRY, dark(CURRY), off=(18, 16), hl_frac=(0.22, 0.22), hl_size=(0.08, 0.05))
    for (x, y, rx, ry, rot, ph) in ((1040, 520, 52, 42, -12, 0.0), (1190, 570, 50, 40, 10, 1.7)):
        pts = blob(x, y, rx, ry, (0.07, 0.05), rot, ph)
        contact_shadow(x+4, y+ry+2, rx*0.8, 8)
        shape(pts, POTATO, dark(POTATO), off=(10, 9), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
        stroke(smooth([(x-16, y+6), (x-4, y+14), (x+12, y+10)], False), DW)
    for (x, y, rx, ry) in ((1135, 490, 44, 34), (1235, 515, 42, 33)):
        pts = ell_pts(x, y, rx, ry, -8)
        contact_shadow(x+4, y+ry+2, rx*0.8, 8)
        shape(pts, CARROT, dark(CARROT), off=(10, 9), hl_frac=(0.30, 0.25), hl_size=(0.15, 0.10))
        stroke(ell_pts(x+3, y+3, rx*0.45, ry*0.45, -8, 60), DW, closed=True)
    for (x, y, rx, ry, rot, ph) in ((1080, 580, 54, 32, 8, 0.6), (1010, 478, 46, 28, -15, 2.4)):
        pts = blob(x, y, rx, ry, (0.09, 0.06), rot, ph)
        contact_shadow(x+4, y+ry+2, rx*0.8, 7)
        shape(pts, PORK, dark(PORK), off=(10, 8), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
        stroke(smooth([(x-20, y-2), (x, y-8), (x+18, y+2)], False), DW)

    # --- スプーン（皿の右手前・柄の先は皿の内側）---
    bowl = ell_pts(1170, 665, 62, 34, -8)
    contact_shadow(1228, 692, 125, 14)
    handle = smooth([(1220,655),(1280,646),(1322,634),(1334,641),(1327,653),(1282,665),(1228,678)], True, 8)
    shape(handle, STEEL, dark(STEEL), hl=False, off=(6, 5))
    shape(bowl, STEEL, dark(STEEL), off=(10, 8), hl_frac=(0.28, 0.28), hl_size=(0.16, 0.12))
    stroke(ell_pts(1172, 667, 38, 18, -8, 60), DW, closed=True)

    food = img.resize((W, H), Image.LANCZOS)
    plate = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    paste_common(plate, 'C-PLATE_curry_45.png', PLATE_ANCHOR, (558, 211))
    out = Image.alpha_composite(plate, food)
    path = os.path.join(HERE, 'out', 'CU-10.png')
    out.save(path)
    bb = out.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
    print(path, 'bbox', bb)

if __name__ == '__main__':
    main()
