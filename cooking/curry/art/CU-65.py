#!/usr/bin/env python3
"""CU-65 斜め45度・お玉ですくってとろみが垂れる。カレーの中身＋お玉＋手（右から）。
使い方: python3 cooking/curry/art/CU-65.py  → cooking/curry/art/out/ に透明 RGBA 1920x1080（または指定サイズ）を出力。
標準ライブラリ＋Pillow。2倍で描いて LANCZOS 縮小。乱数は使わない。"""
import math, os
from PIL import Image, ImageDraw, ImageChops

S = 2                      # 1920座標 -> 3840
W, H = 1920, 1080
HERE = os.path.dirname(os.path.abspath(__file__))
COMMON = os.path.join(HERE, '..', '..', 'common', 'out')
OUT = os.path.join(HERE, 'out')
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def dark(c, k=0.85): return tuple(int(round(v * k)) for v in c)
def mix(a, b, t): return tuple(int(round(a[i]*(1-t) + b[i]*t)) for i in range(3))
LINE = hexc('4A2C1A'); WHITE = (255, 255, 255); CURRY = hexc('A0622D')
POTATO = hexc('E8C77A'); CARROT = hexc('F08A3C'); PORK = hexc('8A5A44')
WOOD = hexc('D9B48A'); STEEL = hexc('9AA5B1'); YELLOW = hexc('FFD54A'); RED = hexc('D9534F')
LW, DW = 6, 3

def new_canvas(w=W, h=H):
    return Image.new('RGBA', (w*S, h*S), (0, 0, 0, 0))
img = new_canvas()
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

def capsule(p0, p1, r, n=24):
    """p0 から p1 への丸端の棒（多角形の点列）。"""
    a = math.atan2(p1[1]-p0[1], p1[0]-p0[0]); pts = []
    for i in range(n+1):
        t = a - math.pi/2 + math.pi*i/n
        pts.append((p1[0]+r*math.cos(t), p1[1]+r*math.sin(t)))
    for i in range(n+1):
        t = a + math.pi/2 + math.pi*i/n
        pts.append((p0[0]+r*math.cos(t), p0[1]+r*math.sin(t)))
    return pts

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

def shape(pts, fill, shade, hl=True, off=(14, 12), line_w=LW, hl_frac=(0.30, 0.28), hl_size=(0.16, 0.08), outline=True):
    """単色塗り＋右下の影1段＋左上のハイライト（白60%）＋主線。"""
    m = mask_of(pts)
    solid(m, fill)
    sh = ImageChops.subtract(m, ImageChops.offset(m, -int(round(off[0]*S)), -int(round(off[1]*S))))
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
    if outline: stroke(pts, line_w, closed=True)

def hl_dot(cx, cy, rx, ry, rot=0):
    """ハイライト（白60%の小楕円）。"""
    hm = Image.new('L', img.size, 0)
    ImageDraw.Draw(hm).polygon([P(p) for p in ell_pts(cx, cy, rx, ry, rot, 40)], fill=255)
    alpha_fill(hm, WHITE, 153)

def contact_shadow(cx, cy, rx, ry, rot=0):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).polygon([P(p) for p in ell_pts(cx, cy, rx, ry, rot, 60)], fill=255)
    alpha_fill(m, LINE, 38)

def clipped(mask, fn):
    """fn の描画を mask の内側だけに残す。"""
    global img
    saved = img
    img = new_canvas()
    fn()
    img.putalpha(ImageChops.multiply(img.getchannel('A'), mask))
    img = Image.alpha_composite(saved, img)

def paste_png(name, anchor, target, scale=1.0, rot=0.0, flip=False):
    """共通素材 PNG を anchor（PNG 内座標）が target（1920座標）に来るよう貼る。rot は反時計回り（度）。"""
    global img
    im = Image.open(os.path.join(COMMON, name)).convert('RGBA')
    ax, ay = anchor
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT); ax = im.width - ax
    k = scale*S
    im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    ax, ay = ax*k, ay*k
    if rot:
        pad = int(math.hypot(im.width, im.height))
        big = Image.new('RGBA', (im.width+2*pad, im.height+2*pad), (0, 0, 0, 0))
        big.paste(im, (pad, pad))
        c = (ax+pad, ay+pad)
        big = big.rotate(rot, resample=Image.BICUBIC, center=c)
        im = big; ax, ay = c
    layer = new_canvas()
    layer.paste(im, (int(round(target[0]*S - ax)), int(round(target[1]*S - ay))))   # 負の位置は切れる
    img = Image.alpha_composite(img, layer)

def save(name, box=None):
    os.makedirs(OUT, exist_ok=True)
    out = img.resize((W, H), Image.LANCZOS)
    if box: out = out.crop(box)
    out.save(os.path.join(OUT, name))

# ---- カレーの中身（4-4 の CU-55 とそろえる: カレー #A0622D、じゃがいも・にんじん・豚肉、影1段・ハイライト）----
def chunk(kind, x, y, k=1.0, rot=0, ph=0.0, flat=1.0):
    """具 1 個。flat<1 で斜め視点（縦につぶす）。"""
    if kind == 'potato':
        pts = blob(x, y, 40*k, 32*k*flat, (0.09, 0.06), rot, ph)
        contact_shadow(x+4, y+30*k*flat, 30*k, 7*flat)
        shape(pts, POTATO, dark(POTATO), off=(9, 7), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
        stroke(smooth([(x-10*k, y+4*k*flat), (x, y+10*k*flat), (x+10*k, y+4*k*flat)], False), DW)
    elif kind == 'carrot':
        pts = blob(x, y, 33*k, 29*k*flat, (0.05, 0.04), rot, ph)
        contact_shadow(x+3, y+27*k*flat, 26*k, 6*flat)
        shape(pts, CARROT, dark(CARROT), off=(8, 7), hl_frac=(0.30, 0.26), hl_size=(0.16, 0.10))
        stroke(ell_pts(x+1, y+1, 13*k, 11*k*flat, 0, 40), DW, closed=True)
    else:
        pts = blob(x, y, 38*k, 27*k*flat, (0.09, 0.06), rot, ph)
        contact_shadow(x+4, y+25*k*flat, 28*k, 6*flat)
        shape(pts, PORK, dark(PORK), off=(9, 7), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
        stroke(smooth([(x-16*k, y-1), (x, y-6*k*flat), (x+14*k, y+2)], False), DW)

def bubble(x, y, r, flat=1.0):
    col = mix(CURRY, WHITE, 0.28)
    pts = ell_pts(x, y, r, r*flat, 0, 40)
    shape(pts, col, dark(col), hl=False, off=(max(2, r*0.22), max(2, r*0.2)), line_w=DW)
    hl_dot(x-r*0.32, y-r*0.34*flat, r*0.25, r*0.16*flat, -20)

# 俯瞰（中心 (960,445)、半径 236 の円）。具の位置は 3 枚で固定
TOP_C = (960, 445); TOP_R = 236
TOP_CHUNKS = [('pork', 880, 330, 1.0, -15, 0.3), ('potato', 1040, 340, 1.0, 10, 1.2), ('carrot', 1120, 440, 1.0, 0, 2.0),
              ('potato', 810, 470, 1.0, -8, 2.2), ('pork', 960, 440, 1.0, 20, 0.9), ('carrot', 1060, 560, 1.0, 0, 0.5),
              ('potato', 900, 580, 1.0, 15, 1.7), ('pork', 1090, 590, 0.9, -10, 2.6), ('carrot', 800, 360, 0.9, 0, 1.1)]
TOP_BUBBLES = [(1000, 395, 13), (865, 520, 11), (1105, 520, 12), (940, 640, 10), (780, 580, 9),
               (1150, 380, 10), (900, 400, 8), (1040, 620, 9), (840, 640, 8), (1170, 560, 9),
               (1010, 500, 8), (770, 440, 9), (930, 285, 9), (1090, 300, 8), (1180, 470, 8),
               (870, 450, 7), (990, 580, 7), (1060, 450, 7), (740, 520, 7), (1130, 610, 8),
               (960, 360, 6), (820, 410, 6), (1000, 665, 7), (1200, 430, 6)]
def top_contents(stage):
    """stage 1/2/3 = 泡 少/中/多。"""
    n = {1: 5, 2: 13, 3: 24}[stage]; ks = {1: 0.8, 2: 1.0, 3: 1.15}[stage]
    cx, cy = TOP_C
    disc = ell_pts(cx, cy, TOP_R, TOP_R, 0, 160)
    shape(disc, CURRY, dark(CURRY), hl=False, off=(16, 14), line_w=DW)
    def inner():
        for kind, x, y, k, rot, ph in TOP_CHUNKS:
            chunk(kind, x, y, k, rot, ph)
        for x, y, r in TOP_BUBBLES[:n]:
            bubble(x, y, r*ks)
    clipped(mask_of(ell_pts(cx, cy, TOP_R-4, TOP_R-4, 0, 160)), inner)

# 斜め45度（鍋の口の中心 (960,285)、中身の楕円）
P45 = (960, 285); C45 = (960, 291); R45 = (228, 78)
CH45 = [('pork', 840, 290, 0.95, -15, 0.3), ('potato', 1000, 270, 0.95, 10, 1.2), ('carrot', 1100, 300, 0.9, 0, 2.0),
        ('potato', 900, 320, 0.9, -8, 2.2), ('pork', 1040, 330, 0.85, 20, 0.9), ('carrot', 800, 322, 0.8, 0, 0.5),
        ('potato', 1150, 270, 0.7, 15, 1.7), ('pork', 910, 265, 0.7, -10, 2.6)]
BUB45 = [(960, 305, 9), (870, 335, 8), (1070, 310, 9), (1130, 330, 7), (780, 300, 7), (985, 250, 7), (1170, 300, 6), (830, 262, 6)]
def contents45(nb=0):
    cx, cy = C45
    disc = ell_pts(cx, cy, R45[0], R45[1], 0, 160)
    shape(disc, CURRY, dark(CURRY), hl=False, off=(14, 10), line_w=DW)
    def inner():
        for kind, x, y, k, rot, ph in CH45:
            chunk(kind, x, y, k, rot, ph, 0.55)
        for x, y, r in BUB45[:nb]:
            bubble(x, y, r, 0.55)
    clipped(mask_of(ell_pts(cx, cy, R45[0]-3, R45[1]-3, 0, 160)), inner)

def wooden_spoon(grip, tip, hand_back=70, blade_len=78, blade_w=26, handle_r=9):
    """木べら。grip（手の位置）から tip（へらの先端側）へ。戻り値は柄の方向ベクトル。"""
    dx, dy = tip[0]-grip[0], tip[1]-grip[1]; L = math.hypot(dx, dy); ux, uy = dx/L, dy/L
    end = (grip[0]-ux*hand_back, grip[1]-uy*hand_back)
    neck = (tip[0]-ux*blade_len*0.55, tip[1]-uy*blade_len*0.55)
    contact_shadow((end[0]+neck[0])/2+8, (end[1]+neck[1])/2+14, L*0.5, 8, math.degrees(math.atan2(dy, dx)))
    shape(capsule(end, neck, handle_r), WOOD, dark(WOOD), hl=False, off=(5, 5), line_w=LW)
    a = math.degrees(math.atan2(dy, dx))
    bc = (tip[0]-ux*blade_len*0.45, tip[1]-uy*blade_len*0.45)
    shape(blob(bc[0], bc[1], blade_len*0.55, blade_w, (0.03, 0.03), a, 0.5), WOOD, dark(WOOD), off=(7, 6), line_w=LW,
          hl_frac=(0.35, 0.3), hl_size=(0.12, 0.1))
    return ux, uy



def draw():
    contents45(0)
    # とろみの垂れ（太い一筋＋先のふくらみ）。波紋は着地点に
    r = dark(CURRY, 0.8)
    stroke(ell_pts(946, 308, 40, 11, 0, 50), DW, r, closed=True)
    stroke(ell_pts(946, 308, 22, 6, 0, 40), DW, r, closed=True)
    L, R_ = [], []
    for i in range(21):
        t = i/20; y = 255 + t*52
        w = 16 - 7*math.sin(t*math.pi*0.9) + 10*max(0, t-0.72)/0.28*(1 if t < 0.98 else 0.6)
        x = 946 + 3*math.sin(t*4)
        L.append((x-w, y)); R_.append((x+w, y))
    drip = L + [(946, 312)] + R_[::-1]
    shape(smooth(drip, True, 4), mix(CURRY, WHITE, 0.22), dark(mix(CURRY, WHITE, 0.22)), hl=False, off=(4, 0), line_w=DW)
    hl_dot(940, 272, 3, 11, 0)
    # お玉（柄→わん）
    grip = (1290, 425)
    bowl_c = (1000, 238)
    ux, uy = grip[0]-bowl_c[0], grip[1]-bowl_c[1]; L_ = math.hypot(ux, uy); ux, uy = ux/L_, uy/L_
    contact_shadow(1170, 360, 150, 6, 36)
    shape(capsule((bowl_c[0]+ux*40, bowl_c[1]+uy*40), (grip[0]+ux*60, grip[1]+uy*60), 8), STEEL, dark(STEEL), hl=False, off=(4, 4), line_w=LW)
    shape(blob(bowl_c[0], bowl_c[1], 66, 46, (0.03, 0.03), -12, 0.4), STEEL, dark(STEEL), off=(10, 8), line_w=LW,
          hl_frac=(0.22, 0.62), hl_size=(0.10, 0.07))
    op = ell_pts(bowl_c[0]-2, bowl_c[1]-12, 54, 22, -12, 60)
    shape(op, mix(CURRY, WHITE, 0.0), dark(CURRY), hl=False, off=(6, 5), line_w=DW)
    paste_png('C-HAND_ladle_grip.png', (248.3, 98.5), grip, scale=0.7, flip=True)

if __name__ == '__main__':
    draw()
    save('CU-65.png')
