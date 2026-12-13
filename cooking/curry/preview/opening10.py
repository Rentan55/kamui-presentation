#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""カレー「3分でわかる 基本のカレー」途中プレビュー 冒頭10秒（0:00-0:10, cut_01・cut_02）。単体スクリプト。
使い方: python3 opening10.py --font /usr/share/fonts/opentype/ipafont-gothic/ipag.ttf --out curry_opening10.mp4 [--ffmpeg ffmpeg]
使うもの: Python 標準ライブラリ・Pillow・numpy・コマンドの ffmpeg のみ。
他の自作ファイルは読み込まない・画像や音のファイルも読み込まない（絵・文字・BGM の描画と合成はすべてこの中）。
フォントだけは --font でパスを受ける。乱数はシード 2026 固定。
出力: 1920x1080 で描いて 1280x720 に縮小、30fps、10.0 秒、H.264 + AAC。"""
import argparse, math, os, random, subprocess, sys, tempfile, time, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops
random.seed(2026)

# =====================================================================
# 絵（描き方ルール v1: フラット・影1段・ハイライト・接地影・線の端は丸く）
# =====================================================================
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def dark(c, k=0.85): return tuple(int(round(v * k)) for v in c)
BG = hexc('FFF8EC'); LINE = hexc('4A2C1A'); WHITE = (255, 255, 255); BROWN = LINE
RICE = WHITE; RICE_SH = hexc('EDE6D6'); CURRY = hexc('A0622D')
POTATO = hexc('E8C77A'); CARROT = hexc('F08A3C'); PORK = hexc('8A5A44')
PLATE = WHITE; STEEL = hexc('9AA5B1'); GREEN = hexc('6BAF5B')
LW, DW = 6, 3
W, H = 1920, 1080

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

def rrect_pts(x0, y0, x1, y1, r, n=10):
    pts = []
    for (cx, cy, a0) in ((x1-r, y0+r, -90), (x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180)):
        for k in range(n+1):
            a = math.radians(a0 + 90*k/n)
            pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    return pts

class Cv:
    """キャンバス。座標は 1920x1080 基準、内部は S 倍（既定 2 = 3840x2160）。"""
    def __init__(s, w=W, h=H, S=2, bg=None):
        s.S = S; s.img = Image.new('RGBA', (int(w*S), int(h*S)), (bg + (255,)) if bg else (0, 0, 0, 0))
    def P(s, p): return (p[0]*s.S, p[1]*s.S)
    def mask_of(s, pts):
        m = Image.new('L', s.img.size, 0)
        ImageDraw.Draw(m).polygon([s.P(p) for p in pts], fill=255); return m
    def solid(s, mask, color):
        layer = Image.new('RGBA', s.img.size, color + (255,)); layer.putalpha(mask)
        s.img = Image.alpha_composite(s.img, layer)
    def alpha_fill(s, mask, color, alpha):
        layer = Image.new('RGBA', s.img.size, color + (0,))
        layer.putalpha(mask.point(lambda v: int(v*alpha/255)))
        s.img = Image.alpha_composite(s.img, layer)
    def stroke(s, pts, w=LW, color=LINE, closed=False):
        d = ImageDraw.Draw(s.img); q = [s.P(p) for p in pts]
        if closed: q = q + [q[0]]
        d.line(q, fill=color + (255,), width=max(1, int(round(w*s.S))), joint='curve')
        r = w*s.S/2
        for x, y in (q if len(q) < 400 else q[::2] + [q[-1]]):
            d.ellipse((x-r, y-r, x+r, y+r), fill=color + (255,))
    def shape(s, pts, fill, shade, hl=True, off=(14, 12), line_w=LW, hl_frac=(0.30, 0.28), hl_size=(0.16, 0.08)):
        """単色塗り＋右下の影1段＋左上のハイライト（白60%）＋主線。"""
        m = s.mask_of(pts); s.solid(m, fill)
        sh = ImageChops.subtract(m, ImageChops.offset(m, -int(off[0]*s.S), -int(off[1]*s.S)))
        s.solid(ImageChops.multiply(sh, m), shade)
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        if hl:
            hx = x0+(x1-x0)*hl_frac[0]; hy = y0+(y1-y0)*hl_frac[1]
            hw, hh = (x1-x0)*hl_size[0], (y1-y0)*hl_size[1]
            hm = Image.new('L', s.img.size, 0)
            ImageDraw.Draw(hm).ellipse((s.P((hx-hw, hy-hh)), s.P((hx+hw, hy+hh))), fill=255)
            s.alpha_fill(ImageChops.multiply(hm, m), WHITE, 153)
        s.stroke(pts, line_w, closed=True)
    def contact_shadow(s, cx, cy, rx, ry):
        m = Image.new('L', s.img.size, 0)
        ImageDraw.Draw(m).ellipse((s.P((cx-rx, cy-ry)), s.P((cx+rx, cy+ry))), fill=255)
        s.alpha_fill(m, LINE, 38)

# ---- 湯気（C-STEAM 本番の形: なめらかな曲線・縁6px・幅は試作の約1.3倍・先端は半円）----
def strand(cv, x0, ybot, Hh, A, cyc, ph, w0, n=240):
    r0, r1 = w0, w0*0.7
    y_a, y_b = ybot - r0, ybot - Hh + r1
    C = []; Wd = []
    for i in range(n+1):
        t = i/n
        C.append((x0 + A*math.sin(2*math.pi*cyc*t + ph), y_a + (y_b-y_a)*t)); Wd.append(w0*(1-0.3*t))
    L, R = [], []
    for i, (x, y) in enumerate(C):
        a, b = C[max(i-1, 0)], C[min(i+1, n)]
        tx, ty = b[0]-a[0], b[1]-a[1]; k = math.hypot(tx, ty); tx, ty = tx/k, ty/k
        nx, ny = -ty, tx
        L.append((x + nx*Wd[i], y + ny*Wd[i])); R.append((x - nx*Wd[i], y - ny*Wd[i]))
    def cap(i, sign, r, m=48):
        x, y = C[i]; a, b = C[max(i-1, 0)], C[min(i+1, n)]
        tx, ty = b[0]-a[0], b[1]-a[1]; k = math.hypot(tx, ty); tx, ty = sign*tx/k, sign*ty/k
        nx, ny = -ty, tx
        return [(x + r*math.cos(th)*nx + r*math.sin(th)*tx, y + r*math.cos(th)*ny + r*math.sin(th)*ty)
                for th in (math.pi*j/m for j in range(m+1))]
    top = cap(n, 1, Wd[n]); bot = cap(0, -1, Wd[0])
    if math.dist(top[0], L[n]) > math.dist(top[-1], L[n]): top = top[::-1]
    if math.dist(bot[0], R[0]) > math.dist(bot[-1], R[0]): bot = bot[::-1]
    poly = L + top + R[::-1] + bot
    cv.solid(cv.mask_of(poly), WHITE)
    cv.stroke(poly, LW, closed=True)

# ---- cut_01: 完成カレーライス（cut_01_color の絵を 1.15 倍。y750 より上に収める）----
def make_cut01(font_path):
    food = Cv()                                   # 透明キャンバスに元の寸法で描く
    cx, cy = 960, 545
    food.contact_shadow(cx+10, cy+162, 470, 32)
    plate = ell_pts(cx, cy, 480, 178)
    food.shape(plate, PLATE, dark(PLATE), hl=True, off=(22, 20), hl_frac=(0.16, 0.30), hl_size=(0.05, 0.05))
    food.stroke(ell_pts(cx, cy-4, 395, 130), DW, closed=True)
    food.contact_shadow(770, 590, 190, 22)
    rice = smooth([(590,540),(600,490),(650,445),(730,425),(815,432),(880,465),(925,520),(915,575),(860,608),(760,618),(650,605)])
    food.shape(rice, RICE, RICE_SH, off=(18, 16), hl_frac=(0.30, 0.25), hl_size=(0.10, 0.06))
    for pts in ([(660,505),(700,480),(745,474)], [(700,560),(755,540),(815,538)], [(790,490),(830,486),(862,504)]):
        food.stroke(smooth(pts, False), DW)
    for (lx, ly, rot) in ((742, 447, -35), (770, 445, 35)):
        food.shape(ell_pts(lx, ly, 20, 10, rot), GREEN, dark(GREEN), hl=False, off=(4, 3), line_w=DW)
    food.contact_shadow(1130, 600, 180, 20)
    curry = smooth([(950,545),(965,490),(1020,455),(1100,445),(1190,450),(1260,480),(1295,530),(1280,580),(1220,612),(1130,622),(1030,612),(975,585)])
    food.shape(curry, CURRY, dark(CURRY), off=(18, 16), hl_frac=(0.22, 0.22), hl_size=(0.08, 0.05))
    for (x, y, rx, ry, rot, ph) in ((1040, 520, 52, 42, -12, 0.0), (1190, 570, 50, 40, 10, 1.7)):
        food.contact_shadow(x+4, y+ry+2, rx*0.8, 8)
        food.shape(blob(x, y, rx, ry, (0.07, 0.05), rot, ph), POTATO, dark(POTATO), off=(10, 9), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
        food.stroke(smooth([(x-16, y+6), (x-4, y+14), (x+12, y+10)], False), DW)
    for (x, y, rx, ry) in ((1135, 490, 44, 34), (1235, 515, 42, 33)):
        food.contact_shadow(x+4, y+ry+2, rx*0.8, 8)
        food.shape(ell_pts(x, y, rx, ry, -8), CARROT, dark(CARROT), off=(10, 9), hl_frac=(0.30, 0.25), hl_size=(0.15, 0.10))
        food.stroke(ell_pts(x+3, y+3, rx*0.45, ry*0.45, -8, 60), DW, closed=True)
    for (x, y, rx, ry, rot, ph) in ((1080, 580, 54, 32, 8, 0.6), (1010, 478, 46, 28, -15, 2.4)):
        food.contact_shadow(x+4, y+ry+2, rx*0.8, 7)
        food.shape(blob(x, y, rx, ry, (0.09, 0.06), rot, ph), PORK, dark(PORK), off=(10, 8), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
        food.stroke(smooth([(x-20, y-2), (x, y-8), (x+18, y+2)], False), DW)
    spoon = SPOON = STEEL
    bowl = ell_pts(1175, 665, 62, 34, -8)
    food.contact_shadow(1235, 692, 130, 14)
    handle = smooth([(1225,655),(1290,645),(1340,632),(1352,640),(1345,652),(1290,664),(1232,678)], True, 8)
    food.shape(handle, SPOON, dark(SPOON), hl=False, off=(6, 5), line_w=LW)
    food.shape(bowl, SPOON, dark(SPOON), off=(10, 8), hl_frac=(0.28, 0.28), hl_size=(0.16, 0.12))
    food.stroke(ell_pts(1177, 667, 38, 18, -8, 60), DW, closed=True)
    # 皿と料理を 1.15 倍（皿の中心 (960,545) を (960,527) へ。接地影の下端は y 約750 以内）
    k = 1.15
    big = food.img.resize((int(3840*k), int(2160*k)), Image.LANCZOS)
    ox = int(round(960*2*k - 960*2)); oy = int(round(545*2*k - 527*2))
    big = big.crop((ox, oy, ox+3840, oy+2160))
    cv = Cv(bg=BG)
    cv.img = Image.alpha_composite(cv.img, big)
    # 湯気3本（本番の形）
    for x0, f, ph in ((815, 0.90, 0.4), (960, 1.0, 2.5), (1105, 0.82, 4.4)):
        strand(cv, x0, 432, 142*f, 11, 0.85 + 0.1*(x0 == 960), ph, 32)
    # タイトル（白＋#4A2C1A 縁 8px、画面上部の横中央）
    d = ImageDraw.Draw(cv.img)
    f = ImageFont.truetype(font_path, 104*2)
    d.text((960*2, 230*2), '3分でわかる 基本のカレー', font=f, fill=WHITE + (255,), anchor='mm',
           stroke_width=8*2, stroke_fill=LINE + (255,))
    return cv.img.convert('RGB')

# ---- cut_02: 鍋（真上から）----
PCX, PCY, PR = 960, 505, 325
def draw_pot(cv):
    cx, cy, R = PCX, PCY, PR
    cv.contact_shadow(cx+14, cy+22, R+10, R+4)                    # 接地影
    for sgn in (-1, 1):                                            # 持ち手は左右（手前に出さない）
        xa, xb = (cx + sgn*(R-40), cx + sgn*(R+105))
        hp = rrect_pts(min(xa, xb), cy-32, max(xa, xb), cy+32, 30)
        cv.shape(hp, STEEL, dark(STEEL), off=(8, 7), line_w=LW, hl_frac=(0.30, 0.25), hl_size=(0.2, 0.12))
        hx = cx + sgn*(R+68)
        cv.stroke(ell_pts(hx, cy, 13, 9), DW, closed=True)         # つり下げ穴
    cv.shape(ell_pts(cx, cy, R, R), STEEL, dark(STEEL), off=(22, 20), hl_frac=(0.14, 0.14), hl_size=(0.07, 0.05))
    Ri = R-36
    inner = ell_pts(cx, cy, Ri, Ri)
    m = cv.mask_of(inner); cv.solid(m, CURRY)
    wall = ImageChops.subtract(m, ImageChops.offset(m, int(16*cv.S), int(14*cv.S)))   # 内側の壁の影（左上）
    cv.solid(ImageChops.multiply(wall, m), dark(CURRY, 0.78))
    cv.stroke(inner, LW, closed=True)
    # カレーの面のつや
    for (ex, ey, rx, ry, rot) in ((-170, -150, 70, 18, -35), (150, 170, 46, 12, -30), (-60, 195, 34, 9, 10)):
        hm = Image.new('L', cv.img.size, 0)
        ImageDraw.Draw(hm).ellipse((cv.P((cx+ex-rx, cy+ey-ry)), cv.P((cx+ex+rx, cy+ey+ry))), fill=255)
        cv.alpha_fill(ImageChops.multiply(hm, m), WHITE, 90)
    # 具（じゃがいも・にんじん・豚肉）
    for (dx, dy, rx, ry, rot, ph) in ((-130, -125, 52, 42, -12, 0.0), (112, -30, 50, 40, 10, 1.7), (-45, 98, 52, 41, 6, 3.1), (160, 140, 46, 38, -8, 4.2)):
        x, y = cx+dx, cy+dy
        cv.contact_shadow(x+4, y+ry+2, rx*0.8, 8)
        cv.shape(blob(x, y, rx, ry, (0.07, 0.05), rot, ph), POTATO, dark(POTATO), off=(10, 9), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
        cv.stroke(smooth([(x-16, y+6), (x-4, y+14), (x+12, y+10)], False), DW)
    for (dx, dy, rx, ry) in ((45, -172, 44, 34), (-195, 30, 42, 33), (165, -140, 43, 33), (-112, 172, 42, 33)):
        x, y = cx+dx, cy+dy
        cv.contact_shadow(x+4, y+ry+2, rx*0.8, 8)
        cv.shape(ell_pts(x, y, rx, ry, -8), CARROT, dark(CARROT), off=(10, 9), hl_frac=(0.30, 0.25), hl_size=(0.15, 0.10))
        cv.stroke(ell_pts(x+3, y+3, rx*0.45, ry*0.45, -8, 60), DW, closed=True)
    for (dx, dy, rx, ry, rot, ph) in ((-25, -45, 54, 32, 8, 0.6), (-205, -85, 46, 28, -15, 2.4), (62, 62, 50, 30, -6, 1.2), (-8, -218, 46, 27, 4, 3.3), (205, 52, 46, 28, 14, 5.0)):
        x, y = cx+dx, cy+dy
        cv.contact_shadow(x+4, y+ry+2, rx*0.8, 7)
        cv.shape(blob(x, y, rx, ry, (0.09, 0.06), rot, ph), PORK, dark(PORK), off=(10, 8), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
        cv.stroke(smooth([(x-20, y-2), (x, y-8), (x+18, y+2)], False), DW)
    # ことこと煮える小さな泡
    for (dx, dy, r) in ((-250, 120, 13), (240, -70, 11), (30, 235, 10), (-90, -250, 12), (95, 25, 9)):
        cv.stroke(ell_pts(cx+dx, cy+dy, r, r*0.8), DW, color=dark(CURRY, 0.7), closed=True)

def make_cut02_pot():
    cv = Cv(bg=BG); draw_pot(cv)
    return cv.img

def make_cut02_ladle(pot_img):
    # 寄り: 同じ鍋の絵を 1.5 倍に引き伸ばした範囲（高解像度のまま切り出し）
    k = 1.5; vx, vy = 940, 535
    bw, bh = 3840/k, 2160/k
    box = (vx*2 - bw/2, vy*2 - bh/2, vx*2 + bw/2, vy*2 + bh/2)
    base = pot_img.resize((3840, 2160), Image.LANCZOS, box=box)
    cv = Cv(); cv.img = base
    # 鍋の面のさざ波（お玉の下）
    for (ex, ey, rx, ry) in ((1010, 700, 215, 60), (1010, 700, 270, 80)):
        cv.stroke(ell_pts(ex, ey, rx, ry), DW, color=dark(CURRY, 0.7), closed=True)
    # お玉の柄（右上から）
    path = smooth([(1130, 470), (1380, 330), (1600, 190), (1730, 112)], False, 30)
    cv.stroke(path, 38, color=LINE)
    cv.stroke(path, 26, color=STEEL)
    cv.stroke([(p[0]-3, p[1]-5) for p in path], 7, color=WHITE)
    tip = smooth([(1730, 112), (1766, 90)], False, 4)
    cv.stroke(tip, 38, color=LINE); cv.stroke(tip, 26, color=STEEL)
    # お玉のおわん
    cx, cy = 1010, 575
    cv.contact_shadow(cx+30, cy+150, 170, 22)
    cv.shape(ell_pts(cx, cy, 175, 138, -18), STEEL, dark(STEEL), off=(16, 14), hl_frac=(0.16, 0.18), hl_size=(0.07, 0.05))
    inner = ell_pts(cx+4, cy+6, 142, 108, -18)
    m = cv.mask_of(inner); cv.solid(m, CURRY)
    wall = ImageChops.subtract(m, ImageChops.offset(m, int(12*cv.S), int(10*cv.S)))
    cv.solid(ImageChops.multiply(wall, m), dark(CURRY, 0.78))
    cv.stroke(inner, DW+1, closed=True)
    hm = Image.new('L', cv.img.size, 0)
    ImageDraw.Draw(hm).ellipse((cv.P((cx-100, cy-60)), cv.P((cx-30, cy-38))), fill=255)
    cv.alpha_fill(ImageChops.multiply(hm, m), WHITE, 90)
    for (dx, dy, rx, ry, rot, ph) in ((-55, -10, 40, 31, -10, 0.2), (60, 25, 36, 29, 8, 1.9)):
        x, y = cx+dx, cy+dy
        cv.shape(blob(x, y, rx, ry, (0.07, 0.05), rot, ph), POTATO, dark(POTATO), off=(8, 7), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
    cv.shape(ell_pts(cx+5, cy-48, 32, 25, -8), CARROT, dark(CARROT), off=(7, 6), hl_frac=(0.30, 0.25), hl_size=(0.15, 0.10))
    cv.stroke(ell_pts(cx+8, cy-45, 14, 11, -8, 60), DW, closed=True)
    cv.shape(blob(cx+5, cy+55, 38, 22, (0.09, 0.06), 6, 0.9), PORK, dark(PORK), off=(8, 6), hl_frac=(0.30, 0.28), hl_size=(0.15, 0.10))
    # したたるカレー
    for (dx, dy) in ((-60, 185), (20, 205), (95, 172)):
        x, y = cx+dx, cy+dy
        drop = smooth([(x, y-22), (x+11, y+2), (x, y+13), (x-11, y+2)], True, 8)
        cv.shape(drop, CURRY, dark(CURRY), hl=False, off=(3, 3), line_w=DW)
    return cv.img

# =====================================================================
# 文字部品（C-TELOP の関数を写したもの。フォントは IPAゴシック）
# =====================================================================
TS = 2
def _canvas(): return Image.new("RGBA", (W * TS, H * TS), (0, 0, 0, 0))
def _down(img): return img.resize((W, H), Image.LANCZOS)
def _font(path, px): return ImageFont.truetype(path, int(round(px * TS)))
def _tw(draw, text, font, stroke): return draw.textlength(text, font=font) / TS + 2 * stroke
def _rr(draw, box, r, fill, outline=None, width=0):
    x0, y0, x1, y1 = [v * TS for v in box]
    draw.rounded_rectangle((x0, y0, x1 - 1, y1 - 1), radius=r * TS, fill=fill, outline=outline, width=width * TS)
def _text(draw, cx, cy, text, font, fill, stroke, stroke_fill, anchor="mm"):
    draw.text((cx * TS, cy * TS), text, font=font, fill=fill, anchor=anchor,
              stroke_width=int(stroke * TS), stroke_fill=stroke_fill)

def subtitle_layer(lines, font_path):
    """字幕: 最下段 y900-1026・52px・白＋#4A2C1A 縁5px・#4A2C1A 60% の角丸帯。文末の「。」は外す。"""
    lines = [ln.rstrip("。") for ln in lines][:2]; n = len(lines)
    layer = _canvas(); d = ImageDraw.Draw(layer)
    f = _font(font_path, 52); pitch = 52 * 1.3; bottom = 1026
    bh = 96 if n == 1 else 141
    bw = max(_tw(d, ln, f, 5) for ln in lines) + 2 * 32
    x0 = (W - bw) / 2
    _rr(d, (x0, bottom - bh, x0 + bw, bottom), 24, BROWN + (153,))
    cy0 = bottom - bh / 2 - (n - 1) * pitch / 2
    for i, ln in enumerate(lines):
        _text(d, W / 2, cy0 + i * pitch, ln, f, WHITE, 5, BROWN)
    return _down(layer)

def number_box_layer(text, font_path):
    """数値枠: 左上 x96-656, y54-194。白(85%)角丸＋#4A2C1A 4px 枠、文字 48px。火加減アイコンなし。"""
    X0, X1, Y0, BH, PAD = 96, 656, 54, 120, 28
    layer = _canvas(); d = ImageDraw.Draw(layer)
    size = 48
    while True:
        f = _font(font_path, size); tw = d.textlength(text, font=f) / TS
        bw = 2 * PAD + tw
        if bw <= X1 - X0 or size <= 28: break
        size -= 1
    _rr(d, (X0, Y0, X0 + bw, Y0 + BH), 24, (255, 255, 255, 217), outline=BROWN + (255,), width=4)
    _text(d, X0 + PAD + tw / 2, Y0 + BH / 2, text, f, BROWN, 0, BROWN)
    return _down(layer)

def badge_layer(text, font_path):
    """右上の小さな「途中プレビュー」（24px、#4A2C1A、半透明の白い角丸の下地）。"""
    layer = _canvas(); d = ImageDraw.Draw(layer)
    f = _font(font_path, 24); tw = d.textlength(text, font=f) / TS
    bw, bh = tw + 28, 40
    x1 = W - 24; x0 = x1 - bw; y0 = 22
    _rr(d, (x0, y0, x1, y0 + bh), 12, (255, 255, 255, 170))
    _text(d, (x0 + x1) / 2, y0 + bh / 2, text, f, BROWN, 0, BROWN)
    return _down(layer)

# =====================================================================
# BGM（bgm.py と同じ合成。共通BGM仕様 v1・カレーのアレンジ。numpy のみ）
# =====================================================================
# =====================================================================
# 共通仕様 v1（定数）
# =====================================================================
SR = 48000
DURATION = 180.0
BPM = 100
BEAT = 60.0 / BPM            # 0.6 s
BAR = BEAT * 4               # 2.4 s
EIGHTH = BEAT / 2
N_BARS = 75
FADE_IN = 0.5
FADE_OUT = 2.0
SEED = 2026
TARGET_RMS_DB = -20.0
PEAK_CEIL_DB = -3.0

NOTE_BASE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(name):
    """'E4' -> 64"""
    return 12 * (int(name[-1]) + 1) + NOTE_BASE[name[0]]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# 共通モチーフ（音名, 拍数）。4 小節。小節ごとのコード（コード名, 拍数）
MOTIF = [
    [("E4", 1), ("G4", 1), ("A4", 1), ("G4", 1)],
    [("E4", 1), ("D4", 0.5), ("C4", 0.5), ("D4", 2)],
    [("E4", 1), ("G4", 1), ("A4", 1), ("C5", 1)],
    [("B4", 1), ("G4", 1), ("C5", 2)],
]
MOTIF_CHORDS = [[("C", 4)], [("G", 4)], [("F", 4)], [("G", 2), ("C", 2)]]
BASIC_PROGRESSION = ["C", "G", "Am", "F"]

# 構成（小節は 1 始まり）
INTRO_BARS = (1, 4)
BODY_UNIT = 8
BODY_FIRST = 5
BODY_MOTIF_STARTS = list(range(5, 69, 8))   # 5,13,...,61（4 小節で 8 小節単位の頭に薄く）
TAIL_BARS = (69, 71)                        # 本体の最後の 3 小節（つなぎ）
TAIL_CHORDS = ["Am", "F", "G"]
FINALE_START = 72                           # 72〜75 小節でモチーフを全体で鳴らす

# コードのボイシング（MIDI）。bass = 根音
VOICINGS = {
    "C":  dict(bass=36, notes=[48, 52, 55, 60, 64]),
    "G":  dict(bass=43, notes=[43, 47, 50, 55, 59]),
    "Am": dict(bass=45, notes=[45, 52, 57, 60, 64]),
    "F":  dict(bass=41, notes=[41, 48, 53, 57, 60]),
}

# =====================================================================
# ARRANGEMENT（カレー）: ここから下のパラメータ／build_events を差し替える
# =====================================================================
# 種別ごとの音量（正規化前の相対値）とパン（-1 左 〜 +1 右）
LEVEL = dict(melody=1.2, arp=0.36, strum=0.28, bass=0.25, bell=0.20, keys=0.12,
             kick=0.50, shaker=0.35)
PAN = dict(melody=0.25, arp=-0.30, strum=-0.30, bass=0.0, bell=0.45, keys=-0.10,
           kick=0.0, shaker=0.30)
KS_T60 = dict(melody=1.8, arp=1.2, strum=1.0)   # Karplus-Strong の減衰（秒, 基音で -60dB）
ARP_PATTERN = [0, 2, 3, 4, 3, 2, 3, 4]          # 8 分ごとに鳴らすボイシングの番号
STRUM_PATTERN = {0: "D", 2: "D", 3: "U", 5: "U", 6: "D", 7: "U"}   # 8 分位置: 下げ/上げ
STRUM_SPREAD = 0.011                            # 弦ごとのずれ（秒）
KICK_FROM_BAR = 3


def bar_chord_plan():
    """各小節のコード進行 [(chord, start_beat, beats)]（1 始まり、長さ 75）"""
    plan = {}
    for bar in range(1, N_BARS + 1):
        if INTRO_BARS[0] <= bar <= INTRO_BARS[1]:
            plan[bar] = MOTIF_CHORDS[bar - 1]
        elif FINALE_START <= bar:
            plan[bar] = MOTIF_CHORDS[bar - FINALE_START]
        elif TAIL_BARS[0] <= bar <= TAIL_BARS[1]:
            plan[bar] = [(TAIL_CHORDS[bar - TAIL_BARS[0]], 4)]
        else:
            pos = (bar - BODY_FIRST) % BODY_UNIT
            if pos < 4:
                plan[bar] = MOTIF_CHORDS[pos]
            else:
                plan[bar] = [(BASIC_PROGRESSION[pos - 4], 4)]
    out = {}
    for bar, lst in plan.items():
        t = 0
        seq = []
        for name, beats in lst:
            seq.append((name, t, beats))
            t += beats
        out[bar] = seq
    return out


def chord_at(plan, bar, beat):
    for name, st, ln in plan[bar]:
        if st <= beat < st + ln:
            return name
    return plan[bar][-1][0]


def bar_start(bar):
    return (bar - 1) * BAR


def build_events(rng):
    """イベント列を作る。(t, kind, midi, dur, vel)。kind は LEVEL のキー"""
    ev = []
    plan = bar_chord_plan()
    motif_log = []

    def add(t, kind, m, dur, vel=1.0):
        ev.append((t, kind, m, dur, vel))

    def add_motif(start_bar, vel, kind="melody", octave=0, log=False):
        for i, bar_notes in enumerate(MOTIF):
            beat = 0.0
            for name, beats in bar_notes:
                t = bar_start(start_bar + i) + beat * BEAT
                m = midi(name) + octave
                add(t, kind, m, beats * BEAT * 0.96, vel)
                if log:
                    motif_log.append((t, start_bar + i, beat + 1, name, hz(m), beats * BEAT))
                beat += beats

    # --- メロディ ---
    add_motif(1, 1.0, log=True)                                  # イントロ
    for b in BODY_MOTIF_STARTS:
        add_motif(b, 0.45)                                        # 本体は薄く
    add_motif(FINALE_START, 0.65)                                # 終盤は全体で
    add_motif(FINALE_START, 0.5, kind="bell", octave=12)

    # --- 小節ごとの伴奏・リズム ---
    for bar in range(1, N_BARS + 1):
        t0 = bar_start(bar)
        finale = bar >= FINALE_START
        if bar <= INTRO_BARS[1]:
            style = "arp"
        elif bar >= TAIL_BARS[0]:
            style = "strum"
        else:
            style = "arp" if ((bar - BODY_FIRST) // BODY_UNIT) % 2 == 0 else "strum"
        last = bar == N_BARS

        # シェイカー（8 分）。最終小節は 3 拍目の手前まで
        for i in range(8):
            if last and i >= 4:
                break
            add(t0 + i * EIGHTH, "shaker", 0, 0.1, 0.55 if i % 2 == 0 else 0.9)
        # キック（1・3 拍）
        if bar >= KICK_FROM_BAR:
            add(t0, "kick", 0, 0.3, 1.0)
            if not last:
                add(t0 + 2 * BEAT, "kick", 0, 0.3, 0.9)

        # ベース（1 拍目＝根音、3 拍目＝5 度）
        for beat, five in ((0, False), (2, True)):
            v = VOICINGS[chord_at(plan, bar, beat)]
            m = v["bass"] + (7 if five else 0)
            add(t0 + beat * BEAT, "bass", m, 2 * BEAT if not last else 3.0, 1.0 if not five else 0.8)
        if last:
            pass

        # コード楽器
        if last:
            # 最終小節: 1 拍目 G / 3 拍目 C を大きく鳴らして C で終える
            for beat in (0, 2):
                v = VOICINGS[chord_at(plan, bar, beat)]
                add_strum(ev, t0 + beat * BEAT, v["notes"], "D", 2.5 if beat else 1.2, 1.0, rng)
        elif style == "arp":
            for i in range(8):
                v = VOICINGS[chord_at(plan, bar, i / 2)]
                n = v["notes"][ARP_PATTERN[i]]
                add(t0 + i * EIGHTH + rng.uniform(-0.003, 0.003), "arp", n, 1.0, 1.0 if i % 2 == 0 else 0.8)
        else:
            for i, d in STRUM_PATTERN.items():
                v = VOICINGS[chord_at(plan, bar, i / 2)]
                add_strum(ev, t0 + i * EIGHTH + rng.uniform(-0.003, 0.003), v["notes"], d,
                          0.55, 1.0 if d == "D" else 0.65, rng)

        # 終盤は鍵盤の和音で厚みを足す
        if finale:
            for beat in (0, 2):
                if last and beat == 0:
                    pass
                name = chord_at(plan, bar, beat)
                ln = 2 * BEAT * 0.98 if not (last and beat == 2) else 3.0
                for m in VOICINGS[name]["notes"][1:4]:
                    add(t0 + beat * BEAT, "keys", m + 12, ln, 0.45)
    return ev, motif_log


def add_strum(ev, t, notes, direction, dur, vel, rng):
    order = list(notes) if direction == "D" else list(notes[1:])[::-1]
    for k, m in enumerate(order):
        ev.append((t + k * STRUM_SPREAD, "strum", m, dur, vel * (1.0 - 0.04 * k)))


# =====================================================================
# 音色合成
# =====================================================================
class Synth:
    def __init__(self, rng):
        self.rng = rng
        self.cache = {}

    # --- Karplus-Strong（ブロック単位でベクトル化）---
    def ks(self, m, t60, length):
        key = ("ks", m, t60)
        if key in self.cache:
            return self.cache[key]
        f = hz(m)
        n = int(round(SR / f - 0.5))              # 平均フィルタの遅延 0.5 サンプル込み
        f_act = SR / (n + 0.5)
        ratio = f / f_act
        raw_len = int(math.ceil(length * SR * ratio)) + 4
        blocks = int(math.ceil(raw_len / n))
        d = 10 ** (-3.0 / (t60 * SR / (n + 0.5)))   # 1 周回あたりの減衰
        g = 0.5 * d
        y = np.zeros((blocks + 1) * n + 2)
        burst = self.rng.uniform(-1, 1, n)
        burst = np.convolve(burst, [0.25, 0.5, 0.25], mode="same")    # 高域を丸める
        burst -= burst.mean()
        y[1:n + 1] = burst
        for k in range(1, blocks):
            s = k * n + 1
            y[s:s + n] = g * (y[s - n:s] + y[s - n - 1:s - 1])
        raw = y[1:1 + blocks * n]
        pos = np.arange(int(length * SR)) * ratio
        pos = pos[pos < len(raw) - 1]
        w = np.interp(pos, np.arange(len(raw)), raw)
        # 立ち上がりを整えて 1 次ローパス気味に（鋭い高域を避ける）
        w = w * np.minimum(1.0, np.arange(len(w)) / (0.002 * SR))
        w = 0.5 * (w + np.concatenate(([0.0], w[:-1])))
        w /= np.max(np.abs(w)) + 1e-9
        self.cache[key] = w
        return w

    # --- 倍音つきサイン波（鍵盤・鉄琴・ベース）---
    def tone(self, kind, m, length):
        key = (kind, m)
        if key in self.cache:
            return self.cache[key]
        t = np.arange(int(length * SR)) / SR
        f = hz(m)
        if kind == "bass":
            parts = [(1.0, 1.0, 0.9), (2.0, 0.30, 0.5), (3.0, 0.10, 0.3)]
            att = 0.010
        elif kind == "bell":
            parts = [(1.0, 1.0, 0.9), (2.0, 0.35, 0.5), (3.0, 0.15, 0.3), (4.2, 0.08, 0.15)]
            att = 0.003
        else:  # keys（やわらかい和音）
            parts = [(1.0, 1.0, 1.2), (2.0, 0.25, 0.7), (3.0, 0.08, 0.4)]
            att = 0.025
        w = np.zeros_like(t)
        for mult, amp, tau in parts:
            if f * mult < 9000:
                w += amp * np.sin(2 * np.pi * f * mult * t) * np.exp(-t / tau)
        w *= np.minimum(1.0, t / att)
        w /= np.max(np.abs(w)) + 1e-9
        self.cache[key] = w
        return w

    def kick(self):
        if "kick" not in self.cache:
            t = np.arange(int(0.4 * SR)) / SR
            fr = 45 + 85 * np.exp(-t / 0.035)
            ph = 2 * np.pi * np.cumsum(fr) / SR
            w = np.sin(ph) * np.exp(-t / 0.10) * np.minimum(1.0, t / 0.003)
            self.cache["kick"] = w / np.max(np.abs(w))
        return self.cache["kick"]

    def shaker(self, accent):
        key = ("shk", accent)
        if key not in self.cache:
            n = int((0.09 if accent else 0.06) * SR)
            t = np.arange(n) / SR
            x = self.rng.uniform(-1, 1, n + 1)
            x = np.diff(x)                                   # 高域寄りのノイズ
            x = np.convolve(x, [1, 2, 3, 4, 3, 2, 1], mode="same") / 16.0   # 高域を丸める（4 kHz 付近から下げる）
            env = np.exp(-t / (0.022 if accent else 0.012)) * np.minimum(1.0, t / 0.004)
            w = x * env
            self.cache[key] = w / np.max(np.abs(w))
        return self.cache[key]


def place(L, R, t, wave_, gain, pan, dur=None):
    i0 = max(0, int(round(t * SR)))
    if i0 >= len(L):
        return
    w = wave_
    if dur is not None:
        n = int((dur + 0.04) * SR)
        if n < len(w):
            w = w[:n].copy()
            r = int(0.04 * SR)
            w[-r:] *= np.linspace(1, 0, r)
    n = min(len(w), len(L) - i0)
    ang = (pan + 1) * math.pi / 4
    gl, gr = math.cos(ang) * math.sqrt(2), math.sin(ang) * math.sqrt(2)
    L[i0:i0 + n] += w[:n] * (gain * gl)
    R[i0:i0 + n] += w[:n] * (gain * gr)


def render(events, rng):
    total = int(round(DURATION * SR))
    L = np.zeros(total)
    R = np.zeros(total)
    syn = Synth(rng)
    for t, kind, m, dur, vel in sorted(events, key=lambda e: e[0]):
        g = LEVEL[kind] * vel
        pan = PAN[kind]
        if kind in KS_T60:
            w = syn.ks(m, KS_T60[kind], min(3.0, KS_T60[kind] + 0.6))
            place(L, R, t, w, g, pan, dur)
        elif kind == "bass":
            place(L, R, t, syn.tone("bass", m, 2.0), g, pan, dur)
        elif kind == "bell":
            place(L, R, t, syn.tone("bell", m, 2.5), g, pan, dur if dur < 2.5 else None)
        elif kind == "keys":
            place(L, R, t, syn.tone("keys", m, 3.2), g, pan, dur)
        elif kind == "kick":
            place(L, R, t, syn.kick(), g, pan)
        elif kind == "shaker":
            place(L, R, t, syn.shaker(vel > 0.7), g, pan)
    return L, R, syn


# =====================================================================
# マスタリング
# =====================================================================
def db(x):
    return 20 * math.log10(max(x, 1e-12))


def master(L, R):
    total = len(L)
    fade = np.ones(total)
    nin = int(FADE_IN * SR)
    nout = int(FADE_OUT * SR)
    fade[:nin] = 0.5 - 0.5 * np.cos(np.pi * np.arange(nin) / nin)
    fade[-nout:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(nout) / nout)
    fade[-1] = 0.0
    ceil = 10 ** (PEAK_CEIL_DB / 20)
    th = 0.45
    for _ in range(4):
        rms = math.sqrt(np.mean((L * fade) ** 2 + (R * fade) ** 2) / 2)
        g = 10 ** (TARGET_RMS_DB / 20) / rms
        L, R = L * g, R * g
        out = []
        for x in (L, R):
            a = np.abs(x)
            over = a > th
            y = x.copy()
            y[over] = np.sign(x[over]) * (th + (ceil - th) * np.tanh((a[over] - th) / (ceil - th)))
            out.append(y)
        L, R = out
    return L * fade, R * fade


def write_wav(path, L, R):
    pcm = np.empty(len(L) * 2, dtype="<i2")
    pcm[0::2] = np.round(np.clip(L, -1, 1) * 32767)
    pcm[1::2] = np.round(np.clip(R, -1, 1) * 32767)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())



# =====================================================================
# 組み立て
# =====================================================================
FPS, DUR, OW, OH = 30, 10.0, 1280, 720
CROSS = 0.3

def make_audio(path):
    """BGM の最初の10秒（bgm.py と同じ合成で作り、先頭 10 秒を切り出す）＋最後 0.5 秒のフェードアウト。"""
    rng = np.random.default_rng(SEED)
    events, _ = build_events(rng)
    L, R, _ = render(events, rng)
    L, R = master(L, R)                     # 先頭 0.5 秒のフェードインは master 内にある
    n = int(DUR * SR); L, R = L[:n].copy(), R[:n].copy()
    nf = int(0.5 * SR)
    fo = 0.5 + 0.5 * np.cos(np.pi * np.arange(nf) / nf)
    L[-nf:] *= fo; R[-nf:] *= fo
    write_wav(path, L, R)

def zoom(img, z, size=(OW, OH)):
    w, h = img.width / z, img.height / z
    box = ((img.width - w) / 2, (img.height - h) / 2, (img.width + w) / 2, (img.height + h) / 2)
    return img.resize(size, Image.LANCZOS, box=box)

def clamp01(x): return max(0.0, min(1.0, x))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--font', required=True)
    ap.add_argument('--out', default='curry_opening10.mp4')
    ap.add_argument('--ffmpeg', default='ffmpeg')
    a = ap.parse_args()
    t0 = time.time()
    cut1 = make_cut01(a.font)
    pot = make_cut02_pot()
    cut11 = pot.convert('RGB')
    cut12 = make_cut02_ladle(pot).convert('RGB')
    small = lambda im: im.resize((OW, OH), Image.LANCZOS)
    badge = small(badge_layer('途中プレビュー', a.font))
    info = small(Image.alpha_composite(number_box_layer('2人分／約30分', a.font),
                                       subtitle_layer(['2人分を、約30分で作ります。'], a.font)))
    both = Image.alpha_composite(badge, info)
    print('描画 %.1f 秒' % (time.time() - t0), file=sys.stderr)

    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, 'bgm10.wav')
    make_audio(wav)
    cmd = [a.ffmpeg, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (OW, OH),
           '-r', str(FPS), '-i', '-', '-i', wav, '-t', '%.3f' % DUR,
           '-c:v', 'libx264', '-crf', '23', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
           '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    c0 = 4.0 - CROSS / 2            # cut_01 -> cut_02 のクロスフェード 3.85-4.15
    c1 = 7.0 - CROSS / 2            # CU-11 -> CU-12 のクロスフェード 6.85-7.15
    for i in range(int(round(DUR * FPS))):
        t = i / FPS
        # cut_01: ゆっくりズームイン 100->105%
        frame = None
        if t < c0 + CROSS:
            frame = zoom(cut1, 1 + 0.05 * clamp01(t / 4.0))
        if t >= c0:
            z2 = 1 + 0.05 * clamp01((t - c0) / (7.0 - c0))          # CU-11 は 100->105%、CU-12 は静止
            f2 = zoom(cut11, z2)
            b = clamp01((t - c1) / CROSS)
            if b > 0: f2 = Image.blend(f2, small(cut12), b)
            frame = f2 if frame is None else Image.blend(frame, f2, clamp01((t - c0) / CROSS))
        fr = frame.convert('RGBA')
        fr = Image.alpha_composite(fr, both if t >= 4.0 else badge)
        p.stdin.write(fr.convert('RGB').tobytes())
    p.stdin.close(); p.wait()
    try: os.remove(wav); os.rmdir(tmp)
    except OSError: pass
    if p.returncode: sys.exit('ffmpeg が失敗しました')
    print('done %.1f 秒' % (time.time() - t0), file=sys.stderr)

if __name__ == '__main__':
    main()
