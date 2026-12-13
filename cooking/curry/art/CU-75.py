#!/usr/bin/env python3
"""CU-75 斜め45度：具をのせた皿 （描き方ルール v1・本番カラー。標準ライブラリ＋Pillow のみ）
使い方: python3 CU-75.py  -> out/CU-75.png （透明 RGBA）。2倍で描いて LANCZOS 縮小。乱数は使わない（毎回同じ画像）。"""
import math, os
from PIL import Image, ImageDraw, ImageChops

S = 2
W, H = 1920, 1080
HERE = os.path.dirname(os.path.abspath(__file__))
COMMON = os.path.join(HERE, '..', '..', 'common', 'out')
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def dark(c, k=0.85): return tuple(int(round(v * k)) for v in c)
BG = hexc('FFF8EC'); LINE = hexc('4A2C1A'); WHITE = (255, 255, 255)
RICE = WHITE; RICE_SH = hexc('EDE6D6'); CURRY = hexc('A0622D')
POTATO = hexc('E8C77A'); CARROT = hexc('F08A3C'); PORK = hexc('8A5A44')
SPOON = hexc('9AA5B1'); WOOD = hexc('D9B48A'); SKIN = hexc('F5CBA7')
LW, DW = 6, 3

img = None
def canvas(w=W, h=H):
    global img
    img = Image.new('RGBA', (w*S, h*S), (0, 0, 0, 0))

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
    sh = ImageChops.subtract(m, ImageChops.offset(m, -off[0]*S, -off[1]*S))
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

def paste_png(path, x, y, scale=1.0):
    """共通素材の PNG を (x,y)=左上 に貼る（1920座標）。"""
    global img
    im = Image.open(path).convert('RGBA')
    im = im.resize((round(im.width*scale*S), round(im.height*scale*S)), Image.LANCZOS)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); layer.paste(im, (round(x*S), round(y*S)))
    img = Image.alpha_composite(img, layer)

def finish(name):
    out = img.resize((img.width//S, img.height//S), Image.LANCZOS)
    d = os.path.join(HERE, 'out'); os.makedirs(d, exist_ok=True)
    out.save(os.path.join(d, name + '.png'))

PLT_TOP = (486, 203, 0.85)      # 皿 C-PLATE_curry_top の左上 x,y と倍率（皿中心 (960,452)）
def plate_top():
    paste_png(os.path.join(COMMON, 'C-PLATE_curry_top.png'), PLT_TOP[0], PLT_TOP[1], PLT_TOP[2])

def rice_top():
    contact_shadow(786, 482, 118, 14)
    pts = blob(782, 450, 140, 124, (0.04, 0.03), 0, 0.8)
    shape(pts, RICE, RICE_SH, off=(18, 16), hl_frac=(0.30, 0.25), hl_size=(0.12, 0.08))
    for p in ([(700,430),(735,410),(785,404)], [(735,480),(790,466),(850,470)], [(810,430),(850,424),(878,446)],
              [(705,478),(722,495),(752,505)]):
        stroke(smooth(p, False), DW)

def curry_top():
    contact_shadow(1138, 484, 118, 14)
    pts = blob(1138, 452, 150, 120, (0.035, 0.03), 0, 2.1)
    shape(pts, CURRY, dark(CURRY), off=(18, 16), hl_frac=(0.26, 0.24), hl_size=(0.10, 0.06))
    for (x, y, rx, ry, rot) in ((1085, 410, 26, 9, -15), (1190, 395, 18, 7, 10), (1205, 480, 22, 8, -10)):
        m = Image.new('L', img.size, 0)
        ImageDraw.Draw(m).polygon([P(p) for p in ell_pts(x, y, rx, ry, rot, 40)], fill=255)
        alpha_fill(m, WHITE, 90)

def hand_sprite(rot_pil):
    """C-HAND_ladle_grip を回して返す: (Image, 回転後の握りの中心)。"""
    im = Image.open(os.path.join(COMMON, 'C-HAND_ladle_grip.png')).convert('RGBA')
    gx, gy = 248.3, 98.5
    w0, h0 = im.size
    r = im.rotate(rot_pil, resample=Image.BICUBIC, expand=True)
    a = math.radians(rot_pil)
    dx, dy = gx-w0/2, gy-h0/2
    nx = dx*math.cos(a) + dy*math.sin(a)
    ny = -dx*math.sin(a) + dy*math.cos(a)
    return r, (r.width/2 + nx, r.height/2 + ny)

def place_hand(rot_pil, gx, gy):
    global img
    im, (px, py) = hand_sprite(rot_pil)
    big = im.resize((im.width*S, im.height*S), Image.LANCZOS)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    layer.paste(big, (round((gx-px)*S), round((gy-py)*S)))
    img = Image.alpha_composite(img, layer)

def capsule(p0, p1, w0, w1=None, n=14):
    w1 = w0 if w1 is None else w1
    ang = math.atan2(p1[1]-p0[1], p1[0]-p0[0])
    pts = []
    for k in range(n+1):
        a = ang - math.pi/2 + math.pi*k/n
        pts.append((p1[0]+w1/2*math.cos(a), p1[1]+w1/2*math.sin(a)))
    for k in range(n+1):
        a = ang + math.pi/2 + math.pi*k/n
        pts.append((p0[0]+w0/2*math.cos(a), p0[1]+w0/2*math.sin(a)))
    return pts


# 斜め45度：CU-74 の上に具（じゃがいも・にんじん・豚肉）をのせ直した皿
canvas()
def plate45():
    paste_png(os.path.join(COMMON, 'C-PLATE_curry_45.png'), 960-558*0.86, 545-211*0.86, 0.86)
def rice45():
    contact_shadow(770, 590, 190, 22)
    rice = smooth([(590,540),(600,490),(650,445),(730,425),(815,432),(880,465),(925,520),(915,575),(860,608),(760,618),(650,605)])
    shape(rice, RICE, RICE_SH, off=(18, 16), hl_frac=(0.30, 0.25), hl_size=(0.10, 0.06))
    for pts in ([(660,505),(700,480),(745,474)], [(700,560),(755,540),(815,538)], [(790,490),(830,486),(862,504)]):
        stroke(smooth(pts, False), DW)
def curry45():
    contact_shadow(1130, 600, 180, 20)
    curry = smooth([(950,545),(965,490),(1020,455),(1100,445),(1190,450),(1260,480),(1295,530),(1280,580),(1220,612),(1130,622),(1030,612),(975,585)])
    shape(curry, CURRY, dark(CURRY), off=(18, 16), hl_frac=(0.22, 0.22), hl_size=(0.08, 0.05))
plate45(); rice45(); curry45()
for (x, y, rx, ry, rot, ph) in ((1040, 520, 52, 42, -12, 0.0), (1190, 570, 50, 40, 10, 1.7)):
    pts = blob(x, y, rx, ry, (0.07, 0.05), rot, ph)
    contact_shadow(x+4, y+ry+2, rx*0.8, 8)
    shape(pts, POTATO, dark(POTATO), off=(10, 9), line_w=LW, hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
    stroke(smooth([(x-16, y+6), (x-4, y+14), (x+12, y+10)], False), DW)
for (x, y, rx, ry) in ((1135, 490, 44, 34), (1235, 515, 42, 33)):
    pts = ell_pts(x, y, rx, ry, -8)
    contact_shadow(x+4, y+ry+2, rx*0.8, 8)
    shape(pts, CARROT, dark(CARROT), off=(10, 9), line_w=LW, hl_frac=(0.30, 0.25), hl_size=(0.15, 0.10))
    stroke(ell_pts(x+3, y+3, rx*0.45, ry*0.45, -8, 60), DW, closed=True)
for (x, y, rx, ry, rot, ph) in ((1080, 580, 54, 32, 8, 0.6), (1010, 478, 46, 28, -15, 2.4)):
    pts = blob(x, y, rx, ry, (0.09, 0.06), rot, ph)
    contact_shadow(x+4, y+ry+2, rx*0.8, 7)
    shape(pts, PORK, dark(PORK), off=(10, 8), line_w=LW, hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
    stroke(smooth([(x-20, y-2), (x, y-8), (x+18, y+2)], False), DW)
finish('CU-75')
