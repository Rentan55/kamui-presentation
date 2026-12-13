#!/usr/bin/env python3
"""カレー 下ごしらえ素材（描き方ルール v1・本番カラー）。標準ライブラリ＋Pillow のみ。
2倍（S=2）で描いて LANCZOS 縮小。乱数は使わない（毎回同じ画像）。透明 RGBA の切り出し PNG を out/ に書く。"""
import math, os
from PIL import Image, ImageDraw, ImageChops

S = 2
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def dark(c, k=0.85): return tuple(int(round(v * k)) for v in c)
def mix(a, b, t): return tuple(int(round(a[i]*(1-t) + b[i]*t)) for i in range(3))
LINE = hexc('4A2C1A'); WHITE = (255, 255, 255)
ONION = hexc('F3E3C3'); ONION_CUT = hexc('FFF6E0'); CARROT = hexc('F08A3C'); POTATO = hexc('E8C77A')
PORK = hexc('B5523B'); FAT = hexc('FFF8EC'); POT = hexc('9AA5B1'); YELLOW = hexc('FFD54A')
WATER = mix(WHITE, POT, 0.45)
LW, DW = 6, 3
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
img = None

def new_canvas(w, h):
    global img
    img = Image.new('RGBA', (w*S, h*S), (0, 0, 0, 0))

def P(p): return (p[0]*S, p[1]*S)

def smooth(pts, closed=True, n=12):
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

def ell_pts(cx, cy, rx, ry, rot=0, n=100):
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

def rrect(cx, cy, w, h, r, n=8):
    pts = []
    for (sx, sy, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oy = cx + sx*(w/2 - r), cy + sy*(h/2 - r)
        for k in range(n+1):
            a = math.radians(a0 + 90*k/n)
            pts.append((ox + r*math.cos(a)*(1 if sx > 0 else 1), oy + r*math.sin(a)))
    # 角ごとに a0 から 90度回す（右下→左下→左上→右上）
    return pts

def tf(pts, cx, cy, s=1.0, rot=0):
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(cx + s*(x*c - y*sn), cy + s*(x*sn + y*c)) for x, y in pts]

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

def shape(pts, fill, shade, hl=True, off=(10, 9), line_w=LW, hl_frac=(0.30, 0.28), hl_size=(0.15, 0.09)):
    """単色塗り＋右下の影1段＋左上ハイライト（白60%）＋主線。"""
    m = mask_of(pts)
    solid(m, fill)
    sh = ImageChops.subtract(m, ImageChops.offset(m, -int(off[0]*S), -int(off[1]*S)))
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

def flat(pts, fill, line_w=DW, outline=True):
    solid(mask_of(pts), fill)
    if outline: stroke(pts, line_w, closed=True)

def contact_shadow(cx, cy, rx, ry):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).ellipse((P((cx-rx, cy-ry)), P((cx+rx, cy+ry))), fill=255)
    alpha_fill(m, LINE, 38)

def save(name, pad=6):
    os.makedirs(OUT, exist_ok=True)
    out = img.resize((img.width//S, img.height//S), Image.LANCZOS)
    bb = out.getbbox()
    out = out.crop((max(bb[0]-pad, 0), max(bb[1]-pad, 0), min(bb[2]+pad, out.width), min(bb[3]+pad, out.height)))
    out.save(os.path.join(OUT, name))

# ---------------- 食材パーツ（ローカル座標・s=拡大・rot=回転）----------------
def lw_for(s): return LW if s >= 0.75 else 4
def dw_for(s): return DW if s >= 0.75 else 2

def onion_half(cx, cy, s=1.0, rot=0):
    """半割の玉ねぎ（切り口を上に向けて置いた状態）。"""
    lw, dw = lw_for(s), dw_for(s)
    contact_shadow(cx+6*s, cy+78*s, 170*s, 18*s)
    skin = tf(smooth([(-175,-8),(-150,50),(-80,86),(10,92),(100,82),(165,45),(180,-8),(120,-56),(0,-72),(-120,-56)], True, 10), cx, cy, s, rot)
    shape(skin, ONION, dark(ONION), off=(12, 10), line_w=lw, hl=False)
    cut = tf(ell_pts(0, -8, 152, 64), cx, cy, s, rot)
    flat(cut, ONION_CUT, lw)
    for k in (0.74, 0.50, 0.26):
        stroke(tf(ell_pts(0, -8, 152*k, 64*k), cx, cy, s, rot), dw, closed=True)
    hm = Image.new('L', img.size, 0)
    hx, hy = tf([(-70, -34)], cx, cy, s, rot)[0]
    ImageDraw.Draw(hm).ellipse((P((hx-26*s, hy-9*s)), P((hx+26*s, hy+9*s))), fill=255)
    alpha_fill(hm, WHITE, 153)
    # 根のひげ（右）と芽の先（左）
    for dy in (-12, 0, 12):
        stroke(tf([(178, -6+dy*0.4), (198, -6+dy)], cx, cy, s, rot), dw, closed=False)
    stroke(tf([(-176, -4), (-196, -14)], cx, cy, s, rot), dw, closed=False)

def onion_wedge(cx, cy, s=1.0, rot=0):
    """くし形に切った玉ねぎ1切れ（横に寝かせた三日月形）。"""
    lw, dw = lw_for(s), dw_for(s)
    contact_shadow(cx+4*s, cy+44*s, 82*s, 9*s)
    body = tf(smooth([(-90,-6),(-86,30),(-52,58),(0,70),(52,58),(86,30),(90,-6),(66,6),(0,14),(-66,6)], True, 10), cx, cy, s, rot)
    shape(body, ONION, dark(ONION), off=(8, 7), line_w=lw, hl=False)
    face = tf(smooth([(-80,-2),(-56,22),(0,32),(56,22),(80,-2),(60,6),(0,13),(-60,6)], True, 8), cx, cy, s, rot)
    solid(mask_of(face), ONION_CUT)
    stroke(tf(smooth([(-62,26),(-30,42),(0,46),(30,42),(62,26)], False, 8), cx, cy, s, rot), dw)

def carrot_whole(cx, cy, s=1.0, rot=0):
    lw, dw = lw_for(s), dw_for(s)
    contact_shadow(cx+6*s, cy+48*s, 190*s, 14*s)
    pts = tf(smooth([(-182,-26),(-130,-38),(-20,-32),(100,-18),(190,2),(110,18),(-10,34),(-130,40),(-184,28)], True, 10), cx, cy, s, rot)
    shape(pts, CARROT, dark(CARROT), off=(10, 9), line_w=lw, hl_frac=(0.22, 0.30), hl_size=(0.10, 0.08))
    stroke(tf(ell_pts(-182, 0, 12, 29), cx, cy, s, rot), dw, closed=True)
    for (x, y, l) in ((-90, 8, 24), (-20, -10, 22), (40, 12, 20), (100, -2, 18)):
        stroke(tf([(x, y), (x+l, y+3)], cx, cy, s, rot), dw)

def carrot_chunk(cx, cy, s=1.0, rot=0):
    lw, dw = lw_for(s), dw_for(s)
    contact_shadow(cx+4*s, cy+34*s, 58*s, 9*s)
    pts = tf(smooth([(-52,-18),(10,-34),(54,-18),(60,14),(18,34),(-34,34),(-62,8)], True, 8), cx, cy, s, rot)
    shape(pts, CARROT, dark(CARROT), off=(8, 7), line_w=lw, hl_frac=(0.30, 0.25), hl_size=(0.14, 0.09))
    stroke(tf(ell_pts(34, -2, 14, 26, 18, 40), cx, cy, s, rot), dw, closed=True)

def potato_whole(cx, cy, s=1.0, rot=0, ph=0.0):
    lw, dw = lw_for(s), dw_for(s)
    contact_shadow(cx+6*s, cy+62*s, 100*s, 12*s)
    pts = tf(blob(0, 0, 105, 66, (0.06, 0.05), 0, ph), cx, cy, s, rot)
    shape(pts, POTATO, dark(POTATO), off=(12, 10), line_w=lw, hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
    for (x, y) in ((-34, 4), (30, -20), (46, 22)):
        stroke(tf(smooth([(x-9, y), (x, y+5), (x+9, y+1)], False, 6), cx, cy, s, rot), dw)

def potato_cube(cx, cy, s=1.0, rot=0, view='45'):
    """一口大のじゃがいも（角の丸い立方体）。"""
    lw, dw = lw_for(s), dw_for(s)
    if view == '45':
        contact_shadow(cx+5*s, cy+44*s, 54*s, 9*s)
        front = tf(rrect(0, 14, 86, 58, 16), cx, cy, s, rot)
        shape(front, dark(POTATO, 0.9), dark(POTATO, 0.8), hl=False, off=(6, 5), line_w=lw)
        top = tf(rrect(0, -8, 86, 52, 18), cx, cy, s, rot)
        shape(top, POTATO, dark(POTATO), off=(6, 5), line_w=lw, hl_frac=(0.30, 0.30), hl_size=(0.16, 0.12))
    else:
        contact_shadow(cx+5*s, cy+36*s, 50*s, 8*s)
        body = tf(rrect(0, 0, 80, 76, 18), cx, cy, s, rot)
        shape(body, POTATO, dark(POTATO), off=(7, 6), line_w=lw, hl_frac=(0.30, 0.28), hl_size=(0.16, 0.10))
        stroke(tf(smooth([(-18, 6), (-4, 12), (14, 8)], False, 6), cx, cy, s, rot), dw)

def pork_piece(cx, cy, s=1.0, rot=0, ph=0.0):
    lw, dw = lw_for(s), dw_for(s)
    contact_shadow(cx+4*s, cy+30*s, 52*s, 8*s)
    pts = tf(blob(0, 0, 58, 36, (0.10, 0.07), 0, ph), cx, cy, s, rot)
    shape(pts, PORK, dark(PORK), off=(8, 7), line_w=lw, hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
    for (x, y, l) in ((-24, 2, 22), (6, -8, 20)):
        stroke(tf(smooth([(x, y), (x+l/2, y-5), (x+l, y)], False, 6), cx, cy, s, rot), dw, color=mix(PORK, FAT, 0.75))

def pork_slab(cx, cy, s=1.0, rot=0, ph=0.0):
    """切る前の大きな豚こま肉の1枚。"""
    lw, dw = lw_for(s), dw_for(s)
    contact_shadow(cx+6*s, cy+54*s, 110*s, 12*s)
    pts = tf(blob(0, 0, 120, 56, (0.10, 0.07), 0, ph, 16), cx, cy, s, rot)
    shape(pts, PORK, dark(PORK), off=(12, 10), line_w=lw, hl_frac=(0.28, 0.26), hl_size=(0.14, 0.09))
    for (x, y, w, r) in ((-44, 8, 36, 8), (30, -14, 34, -12), (46, 22, 26, 6)):
        stroke(tf(smooth([(x-w, y), (x, y-9), (x+w, y)], False, 6), cx, cy, s, rot+r), dw+1, color=mix(PORK, FAT, 0.75))

def capsule(p0, p1, w0, w1=None, n=14):
    """p0 から p1 までの丸端の棒（太さ w0→w1）。"""
    w1 = w0 if w1 is None else w1
    ang = math.atan2(p1[1]-p0[1], p1[0]-p0[0])
    pts = []
    for k in range(n+1):          # p1 側の丸み
        a = ang - math.pi/2 + math.pi*k/n
        pts.append((p1[0]+w1/2*math.cos(a), p1[1]+w1/2*math.sin(a)))
    for k in range(n+1):          # p0 側の丸み
        a = ang + math.pi/2 + math.pi*k/n
        pts.append((p0[0]+w0/2*math.cos(a), p0[1]+w0/2*math.sin(a)))
    return pts

def place_hand(rot_pil, gx, gy):
    """手を回して、握りの中心が (gx,gy) に来るよう貼る。"""
    global img
    im, (px, py) = hand_sprite(rot_pil)
    big = im.resize((im.width*S, im.height*S), Image.LANCZOS)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    layer.paste(big, (round((gx-px)*S), round((gy-py)*S)))
    img = Image.alpha_composite(img, layer)

def bowl_base(cx, cy):
    BOWL = YELLOW
    contact_shadow(cx+8, cy+182, 190, 18)
    body = smooth([(cx-215, cy), (cx-202, cy+92), (cx-130, cy+158), (cx, cy+178), (cx+130, cy+158), (cx+202, cy+92), (cx+215, cy), (cx, cy+30)], True, 10)
    shape(body, BOWL, dark(BOWL), off=(16, 12), hl=False)
    rim = ell_pts(cx, cy, 215, 78)
    shape(rim, BOWL, dark(BOWL), off=(8, 6), hl=False)
    inner = ell_pts(cx, cy+2, 192, 62)
    flat(inner, dark(BOWL, 0.88), DW)
    # 縁のハイライト
    hm = Image.new('L', img.size, 0)
    ImageDraw.Draw(hm).ellipse((P((cx-176, cy+112)), P((cx-120, cy+124))), fill=255)
    ImageDraw.Draw(hm).ellipse((P((cx-170, cy+60)), P((cx-150, cy+100))), fill=255)
    alpha_fill(hm, WHITE, 153)
    return cx, cy

def water(cx, cy):
    w = ell_pts(cx, cy+6, 170, 50)
    flat(w, WATER, DW)
    hm = Image.new('L', img.size, 0)
    ImageDraw.Draw(hm).ellipse((P((cx-110, cy-14)), P((cx-50, cy-2))), fill=255)
    alpha_fill(hm, WHITE, 153)
    for (x, y, l) in ((40, 8, 36), (-20, 26, 30)):
        stroke(smooth([(cx+x, cy+y), (cx+x+l/2, cy+y-4), (cx+x+l, cy+y)], False, 6), DW)
    return w

def main():
    new_canvas(480, 320)
    bowl_base(240, 100); water(240, 100)
    save('CU-35.png')
    new_canvas(480, 320)
    bowl_base(240, 100)
    w = water(240, 100)
    for (x, y, r) in ((-80, 10, -8), (-10, 2, 10), (62, 12, -12), (-34, 26, 6), (30, 28, -4)):
        potato_cube(240+x, 100+y, 0.62, r, 'top')
    wm = mask_of(w); alpha_fill(wm, WATER, 110)       # 水の中に沈んだ表現（淡い水を重ねる）
    stroke(w, DW, closed=True)
    stroke(smooth([(240-120, 100+34), (240-60, 100+28), (240, 100+34)], False, 6), DW)
    save('CU-35_potato.png')

if __name__ == '__main__':
    main()
