#!/usr/bin/env python3
"""cut_26 完成カレーライス（斜め45度・皿・ご飯・カレー・スプーン・湯気）1920x1080 RGB・文字なし
標準ライブラリ＋Pillow＋numpy のみ・1本で完結。使い方: python3 cut_26_standalone.py [--font ipag.ttf] --out cut_26.png
乱数はシード2026固定（実際には乱数は使わない）。"""
import argparse, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops
random.seed(2026)
S = 2                      # 1920座標 -> 3840
W, H = 1920, 1080
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def dark(c, k=0.85): return tuple(int(round(v * k)) for v in c)
BG = hexc('FFF8EC'); LINE = hexc('4A2C1A'); WHITE = (255, 255, 255)
RICE = WHITE; RICE_SH = hexc('EDE6D6'); CURRY = hexc('A0622D')
POTATO = hexc('E8C77A'); CARROT = hexc('F08A3C'); PORK = hexc('8A5A44')
PLATE = WHITE; SPOON = hexc('9AA5B1'); GREEN = hexc('6BAF5B')
LW, DW = 6, 3              # 主線・細部（1920座標）

img = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0))
K = 1.15; OX, OY = 960, 440      # cut_01 座標 (960,545) -> (960,440) へ 1.15 倍

def P(p): return ((OX+(p[0]-960)*K)*S, (OY+(p[1]-545)*K)*S)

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


# ---- 皿（C-PLATE curry_45）----
def arc(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx*math.cos(math.radians(a0 + (a1-a0)*i/n)),
             cy + ry*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]
def ell(cx, cy, rx, ry, rot=0, n=160):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(cx + rx*math.cos(2*math.pi*i/n)*c - ry*math.sin(2*math.pi*i/n)*s,
             cy + rx*math.cos(2*math.pi*i/n)*s + ry*math.sin(2*math.pi*i/n)*c) for i in range(n)]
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

def make_plate():
    a = Art(1500, 900)
    cx, cy = 750, 450
    rx, ry = 480*1.15, 178*1.15
    k = rx/480.0
    a.contact(cx+10*k, cy+ry-16*k, 470*k, 32*k)
    a.shape(ell(cx, cy, rx, ry), WHITE, dark(WHITE), off=(22*k, 20*k), hl=(cx-0.68*rx, cy-0.40*ry, 0.10*rx, 0.10*ry, 0))
    a.stroke(ell(cx, cy-4*k, rx*(395/480.0), ry*0.73), DW, closed=True)
    bb = a.img.getchannel('A').getbbox(); margin = 3
    x0 = max(0, bb[0]//S - margin); y0 = max(0, bb[1]//S - margin)
    x1 = min(1500, -(-bb[2]//S) + margin); y1 = min(900, -(-bb[3]//S) + margin)
    im = a.img.crop((x0*S, y0*S, x1*S, y1*S)).resize((x1-x0, y1-y0), Image.LANCZOS)
    return im, (cx-x0, cy-y0)

# ---- 湯気（C-STEAM）----
class Cv:
    """透明キャンバス。座標は基準px、内部は S 倍。"""
    def __init__(s, w, h, S=2):
        s.S = S; s.img = Image.new('RGBA', (int(w*S), int(h*S)), (0, 0, 0, 0))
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
    def finish(s, target_w=None):
        """透明余白を切り詰め、LANCZOS で縮小。戻り値 (画像, 切り詰め左上の基準座標)。"""
        bb = s.img.getchannel('A').getbbox(); S = s.S
        l, t = bb[0]//S*S, bb[1]//S*S; r, b = -(-bb[2]//S)*S, -(-bb[3]//S)*S
        im = s.img.crop((l, t, r, b)); w, h = (r-l)//S, (b-t)//S
        if target_w:
            h = int(round(h*target_w/w)); w = target_w
        return im.resize((w, h), Image.LANCZOS), (l/S, t/S)

def strand(cv, x0, ybot, H, A, cyc, ph, w0, n=240):
    """1本の湯気。ybot=下端、H=全高（半円の先端込み）。"""
    r0, r1 = w0, w0*0.5                      # 下端・上端の半幅
    y_a, y_b = ybot - r0, ybot - H + r1      # 中心線の両端
    C = []; Wd = []
    for i in range(n+1):
        t = i/n
        C.append((x0 + A*math.sin(2*math.pi*cyc*t + ph), y_a + (y_b-y_a)*t)); Wd.append(w0*(1-0.5*t))
    L, R = [], []
    for i, (x, y) in enumerate(C):
        a, b = C[max(i-1, 0)], C[min(i+1, n)]
        tx, ty = b[0]-a[0], b[1]-a[1]; k = math.hypot(tx, ty); tx, ty = tx/k, ty/k
        nx, ny = -ty, tx                       # 法線
        L.append((x + nx*Wd[i], y + ny*Wd[i])); R.append((x - nx*Wd[i], y - ny*Wd[i]))
    def cap(i, sign, r, m=48):
        x, y = C[i]; a, b = C[max(i-1, 0)], C[min(i+1, n)]
        tx, ty = b[0]-a[0], b[1]-a[1]; k = math.hypot(tx, ty); tx, ty = sign*tx/k, sign*ty/k
        nx, ny = -ty, tx
        return [(x + r*(math.cos(th)*nx + math.sin(th)*ty*0 + math.sin(th)*tx*0) + r*math.sin(th)*tx,
                 y + r*math.cos(th)*ny + r*math.sin(th)*ty) for th in (math.pi*j/m for j in range(m+1))]
    top = cap(n, 1, Wd[n])                       # 左→右（先端の半円）
    bot = cap(0, -1, Wd[0])                      # 右→左（下端の半円）
    # 向き合わせ: top は L[n] から R[n]、bot は R[0] から L[0] となるよう並べ替える
    if math.dist(top[0], L[n]) > math.dist(top[-1], L[n]): top = top[::-1]
    if math.dist(bot[0], R[0]) > math.dist(bot[-1], R[0]): bot = bot[::-1]
    poly = L + top + R[::-1] + bot
    # 半透明: 塗り 白70%、縁 #4A2C1A 3px を 80%。上へ行くほど薄く（下端 1.0 → 先端 0.45）
    S = cv.S; sz = cv.img.size
    fm = cv.mask_of(poly)
    sm = Image.new('L', sz, 0); d = ImageDraw.Draw(sm); q = [cv.P(p) for p in poly] + [cv.P(poly[0])]
    d.line(q, fill=255, width=max(1, int(round(STEAM_LW*S))), joint='curve')
    rr = STEAM_LW*S/2
    for x, y in q[::2] + [q[-1]]:
        d.ellipse((x-rr, y-rr, x+rr, y+rr), fill=255)
    ytop, ybt = (ybot-H)*S, ybot*S
    grad = Image.new('L', sz, 0); gd = ImageDraw.Draw(grad)
    for yy in range(max(0, int(ytop)-2), min(sz[1], int(ybt)+3)):
        t = min(1.0, max(0.0, (yy-ytop)/(ybt-ytop)))        # 0=先端 1=下端
        gd.line([(0, yy), (sz[0], yy)], fill=int(255*(0.45+0.55*t)))
    for m, col, al in ((fm, WHITE, 0.70), (sm, LINE, 0.80)):
        a = ImageChops.multiply(m, grad).point(lambda v, al=al: int(v*al))
        layer = Image.new('RGBA', sz, col + (0,)); layer.putalpha(a)
        cv.img = Image.alpha_composite(cv.img, layer)

STEAM_LW = 3                  # 湯気の縁の太さ（本体の縁 6px の半分）
SPECS = {   # 名前: (全高, 帯の半幅, 振れ幅, 間隔)
    'l': (220, 20, 13, 100),     # 大（皿用）高さ約220px。半幅20（旧34の約6割）
    's': (160, 15, 10, 72),      # 小（鍋用）高さ約160px。半幅15（旧25の約6割）
}
PHASES = {1: (0.4, 2.5, 4.4, (0.90, 1.0, 0.82)), 2: (3.0, 5.4, 1.2, (0.84, 0.92, 1.0))}

def make_steam(size, var):
    H, w0, A, gap = SPECS[size]; ph = PHASES[var]
    cv = Cv(3*gap + 200, H + 40, S=2)
    for k in range(3):
        strand(cv, 100 + gap*(k+1), H + 20, H*ph[3][k], A, 0.85 + 0.1*(k == 1), ph[k], w0)
    return cv.finish()


def main():
    global img
    ap = argparse.ArgumentParser(); ap.add_argument('--font'); ap.add_argument('--out', default='cut_26.png'); a = ap.parse_args()
    pl, (ax, ay) = make_plate()
    pl = pl.resize((pl.width*S, pl.height*S), Image.LANCZOS)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    layer.paste(pl, ((960-ax)*S, (440-ay)*S))
    img = Image.alpha_composite(img, layer)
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

    # --- スプーン（皿の右手前・柄を皿の内側に収める）---
    bowl = ell_pts(1175, 665, 62, 34, -8)
    contact_shadow(1225, 692, 120, 14)
    handle = smooth([(1225,655),(1275,646),(1315,636),(1325,643),(1318,654),(1275,665),(1232,678)], True, 8)
    shape(handle, SPOON, dark(SPOON), hl=False, off=(6, 5), line_w=LW)
    shape(bowl, SPOON, dark(SPOON), off=(10, 8), line_w=LW, hl_frac=(0.28, 0.28), hl_size=(0.16, 0.12))
    stroke(ell_pts(1177, 667, 38, 18, -8, 60), DW, closed=True)


    dish = img.resize((W, H), Image.LANCZOS)
    fr = Image.alpha_composite(Image.new('RGBA', (1920, 1080), BG + (255,)), dish)
    st, _ = make_steam('l', 1)
    fr.alpha_composite(st, (960 - st.width // 2, 392 - st.height))
    fr.convert('RGB').save(a.out)

if __name__ == '__main__':
    main()
