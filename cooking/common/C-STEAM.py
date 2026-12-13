#!/usr/bin/env python3
"""C-STEAM 湯気3本（RGBA）。カレー用 本番（3本の基準）。
画風の基準: cooking/curry/art/trial/cut_01_color.py
半透明の白帯（白70%）・縁 #4A2C1A 3px（不透明度80%）。上ほど細く薄く。帯の半幅は大20・小15。中心線をサイン波の細かい点（1本240点）で結び、
帯の左右の縁も細かい点、先端は半円で丸く閉じる（折れ線にしない）。
使い方: python3 cooking/common/C-STEAM.py --out-dir cooking/common/out
標準ライブラリ＋Pillow のみ。他の自作ファイルは import しない。"""
# ---- 共通の描画キット（各スクリプトに同じものを持つ。import しない）----
import argparse, json, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageChops
random.seed(2026)          # 乱数はシード固定（この素材では乱数を使わない）

def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def dark(c, k=0.85): return tuple(int(round(v * k)) for v in c)
BG = hexc('FFF8EC'); LINE = hexc('4A2C1A'); WHITE = (255, 255, 255)
YEL = hexc('FFD54A'); RED = hexc('D9534F'); POT = hexc('9AA5B1'); ORANGE = hexc('FF7A2F')
LW, DW = 6, 3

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

def rrect_pts(x0, y0, x1, y1, r, n=10):
    pts = []
    for (cx, cy, a0) in ((x1-r, y0+r, -90), (x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180)):
        for k in range(n+1):
            a = math.radians(a0 + 90*k/n)
            pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    return pts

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
    def dashed(s, pts, on, off, w=DW, color=LINE, closed=False):
        q = list(pts) + ([pts[0]] if closed else []); run = []; acc = 0.0; drawing = True
        for (a, b) in zip(q[:-1], q[1:]):
            L = math.hypot(b[0]-a[0], b[1]-a[1]); pos = 0.0
            while pos < L:
                lim = (on if drawing else off) - acc; step = min(lim, L-pos)
                u0, u1 = pos/L, (pos+step)/L
                if drawing:
                    if not run: run.append((a[0]+(b[0]-a[0])*u0, a[1]+(b[1]-a[1])*u0))
                    run.append((a[0]+(b[0]-a[0])*u1, a[1]+(b[1]-a[1])*u1))
                pos += step; acc += step
                if acc >= (on if drawing else off) - 1e-9:
                    if drawing and len(run) > 1: s.stroke(run, w, color)
                    run = []; acc = 0.0; drawing = not drawing
        if drawing and len(run) > 1: s.stroke(run, w, color)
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
    def finish(s, target_w=None):
        """透明余白を切り詰め、LANCZOS で縮小。戻り値 (画像, 切り詰め左上の基準座標)。"""
        bb = s.img.getchannel('A').getbbox(); S = s.S
        l, t = bb[0]//S*S, bb[1]//S*S; r, b = -(-bb[2]//S)*S, -(-bb[3]//S)*S
        im = s.img.crop((l, t, r, b)); w, h = (r-l)//S, (b-t)//S
        if target_w:
            h = int(round(h*target_w/w)); w = target_w
        return im.resize((w, h), Image.LANCZOS), (l/S, t/S)

def flame_pts(bx, by, w, h, lean=0.0, rot=0.0):
    """炎の外形（下が丸く、上がとがる）。(bx,by)=根もと中央、w 幅、h 高さ、rot=傾き（度、0=真上）。"""
    u = [(0, 0.0), (0.70, 0.07), (0.98, 0.30), (0.80, 0.55), (0.42, 0.78), (0.13, 0.92),
         (0.03+lean*0.4, 1.0), (-0.22, 0.84), (-0.58, 0.64), (-0.98, 0.36), (-0.74, 0.08)]
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for (x, v) in u:
        dx, dy = x*w/2, -v*h
        out.append((bx + dx*c - dy*s, by + dx*s + dy*c))
    return smooth(out, True, 12)

def draw_flame(cv, bx, by, w, h, lw=LW, dw=DW, lean=0.0, rot=0.0, off=(8, 7), inner=True):
    cv.shape(flame_pts(bx, by, w, h, lean, rot), ORANGE, dark(ORANGE), hl=False, off=off, line_w=lw)
    if inner:
        ix, iy = (math.sin(math.radians(rot))*-0.0, 0)
        cv.shape(flame_pts(bx, by - 0.03*h*math.cos(math.radians(rot)), w*0.52, h*0.56, lean, rot),
                 YEL, dark(YEL), hl=False, off=(max(2, off[0]*0.4), max(2, off[1]*0.4)), line_w=dw)

def write_manifest(out_dir, asset, items, note=''):
    with open(os.path.join(out_dir, asset + '.json'), 'w', encoding='utf-8') as f:
        json.dump({'asset': asset, 'version': 'カレー用 本番（3本の基準）', 'note': note, 'files': items},
                  f, ensure_ascii=False, indent=2)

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

def make(size, var):
    H, w0, A, gap = SPECS[size]; ph = PHASES[var]
    cv = Cv(3*gap + 200, H + 40, S=2)
    for k in range(3):
        strand(cv, 100 + gap*(k+1), H + 20, H*ph[3][k], A, 0.85 + 0.1*(k == 1), ph[k], w0)
    return cv.finish()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out-dir', default='cooking/common/out')
    ap.add_argument('--font', default=None)       # 未使用（共通の引数）
    a = ap.parse_args(); os.makedirs(a.out_dir, exist_ok=True); items = []
    for size in ('l', 's'):
        for var in (1, 2):
            im, (ox, oy) = make(size, var); name = f'C-STEAM_steam_{size}_{var}.png'
            im.save(os.path.join(a.out_dir, name))
            items.append({'file': name, 'width': im.width, 'height': im.height,
                          'anchor': 'bottom_center', 'anchor_xy': [im.width//2, im.height],
                          'use': '皿用' if size == 'l' else '鍋用', 'pair': f'steam_{size}_1 と _2 を切り替えてゆらぎ'})
    write_manifest(a.out_dir, 'C-STEAM', items, '置く基準点は画像の下端中央（湯気の根もと）。')

if __name__ == '__main__':
    main()
