#!/usr/bin/env python3
"""CU-12 お玉でカレーをすくう寄り（斜め45度）。出力は透明RGBA 1920x1080 の2枚:
 out/CU-12_pot.png : C-POT_45（anchor を (960,285)=C-BG-STOVE-45 の pot_base_center の200px上に）＋カレー面（鍋ごと1枚）
 out/CU-12.png     : お玉（椀に具入りカレー・柄・したたり）。手は C-HAND_ladle_grip を grip (700,335) に重ねる（組み立て側）
標準ライブラリ＋Pillow。描き方ルール v1。"""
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

POT_ANCHOR = (960, 285)          # C-POT_45 の anchor（リム楕円の中心）。鍋の底の中心は (960,485)
RIM = (960, 289, 238, 86)        # contents_ellipse（anchor +4）
BOWL = (1010, 262)               # お玉の椀の縁の中心
GRIP = (700, 335)                # お玉の柄を握る位置（C-HAND_ladle_grip の grip_point を重ねる。組み立てで 1.25 倍に寄る前の座標）

def make_pot():
    """鍋(斜め45度)の中のカレー面。C-POT_45 に重ねる前提で、鍋ごと1枚にして書き出す。"""
    global img
    cx, cy, rx, ry = RIM
    surf = ell_pts(cx, cy, rx-10, ry-9, 0, 160)
    shape(surf, CURRY, dark(CURRY), hl=False, off=(12, 8), line_w=LW)
    for (dx, dy, a, b, rot) in ((-120, -30, 30, 6, -8), (130, -35, 26, 5, 6), (-30, 48, 30, 6, 0), (150, 25, 22, 5, -6), (-175, 15, 18, 4, 0)):
        solid(mask_of(ell_pts(cx+dx, cy+dy, a, b, rot, 40)), BROTH)
    items = [('potato', -150, 8, 0.2), ('potato', 100, -40, 1.5), ('potato', -45, 36, 3.0),
             ('carrot', -105, -36, 0), ('carrot', 160, 22, 0), ('carrot', 30, 44, 0),
             ('pork', -185, -14, 0.6), ('pork', -15, -48, 2.2), ('pork', 80, 5, 1.0)]
    items.sort(key=lambda t: t[2])
    for kind, dx, dy, ph in items:
        x, y = cx+dx, cy+dy
        if kind == 'potato':
            pts = blob(x, y, 40, 22, (0.07, 0.05), -6, ph)
            contact_shadow(x+3, y+6, 34, 14)
            shape(pts, POTATO, dark(POTATO), off=(7, 6), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.12))
            stroke(smooth([(x-12, y+3), (x-2, y+8), (x+9, y+5)], False), DW)
        elif kind == 'carrot':
            pts = ell_pts(x, y, 32, 19, -4, 80)
            contact_shadow(x+3, y+6, 28, 13)
            shape(pts, CARROT, dark(CARROT), off=(7, 6), hl_frac=(0.28, 0.25), hl_size=(0.15, 0.12))
            stroke(ell_pts(x+2, y+2, 14, 8, -4, 50), DW, closed=True)
        else:
            pts = blob(x, y, 40, 19, (0.09, 0.06), -5, ph)
            contact_shadow(x+3, y+6, 33, 12)
            shape(pts, PORK, dark(PORK), off=(7, 6), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.12))
            stroke(smooth([(x-14, y-1), (x, y-5), (x+13, y+1)], False), DW)
    for dx, dy, r in ((-70, 10, 6), (125, 40, 5), (-160, -35, 5)):
        stroke(ell_pts(cx+dx, cy+dy, r, r*0.6, 0, 24), DW, closed=True)
    layer = img.resize((W, H), Image.LANCZOS)
    pot = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    paste_common(pot, 'C-POT_45.png', POT_ANCHOR, (451, 106))
    # リムの縁線の内側だけにカレーを見せる（楕円でクリップ）
    clip = Image.new('L', (W*S, H*S), 0)
    ImageDraw.Draw(clip).ellipse((P((cx-rx+8, cy-ry+7)), P((cx+rx-8, cy+ry-7))), fill=255)
    clip = clip.resize((W, H), Image.LANCZOS)
    a = ImageChops.multiply(layer.getchannel('A'), clip)
    layer.putalpha(a)
    out = Image.alpha_composite(pot, layer)
    out.save(os.path.join(HERE, 'out', 'CU-12_pot.png'))
    img = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0))

def make_ladle():
    bx, by = BOWL
    # したたり（椀の底から面へ）
    drip = smooth([(bx+4, by+66), (bx+10, by+78), (bx+6, by+88), (bx-2, by+86), (bx-4, by+76)], True, 8)
    shape(drip, CURRY, dark(CURRY), hl=False, off=(3, 3), line_w=DW)
    ring = ell_pts(bx+2, by+98, 34, 9, 0, 60)
    stroke(ring, DW, closed=True)
    # 柄（椀の左端から手元へ。太さ 15→24）
    h0 = (bx-70, by+8); h1 = (GRIP[0]-14, GRIP[1]+10)
    contact_shadow(*((h0[0]+h1[0])/2+12, (h0[1]+h1[1])/2+34), 140, 8) if False else None
    shape(capsule(h0, h1, 15, 24), STEEL, dark(STEEL), off=(5, 5), line_w=LW, hl_frac=(0.5, 0.35), hl_size=(0.20, 0.10))
    # 椀の外側（下の膨らみ）→ 縁の楕円 → 中のカレー
    body = ell_pts(bx, by+18, 82, 52, -8, 120)
    shape(body, STEEL, dark(STEEL), off=(12, 9), hl_frac=(0.22, 0.45), hl_size=(0.10, 0.12))
    rim = ell_pts(bx, by, 82, 28, -8, 120)
    shape(rim, STEEL, dark(STEEL), hl=False, off=(4, 3), line_w=LW)
    inner = ell_pts(bx+1, by+1, 68, 20, -8, 120)
    shape(inner, CURRY, dark(CURRY), hl=False, off=(8, 4), line_w=DW)
    # 椀の中の具（じゃがいもとにんじんの頭）
    pt = blob(bx-18, by-3, 24, 11, (0.07, 0.05), -8, 0.4)
    shape(pt, POTATO, dark(POTATO), off=(4, 3), line_w=DW, hl_frac=(0.30, 0.28), hl_size=(0.15, 0.15))
    ct = ell_pts(bx+30, by+2, 17, 8, -8, 50)
    shape(ct, CARROT, dark(CARROT), off=(3, 3), line_w=DW, hl_frac=(0.28, 0.25), hl_size=(0.15, 0.15))
    finish(os.path.join(HERE, 'out', 'CU-12.png'))

def main():
    make_pot()
    make_ladle()

if __name__ == '__main__':
    main()
