#!/usr/bin/env python3
"""C-FIRE 炎（RGBA）。カレー用 本番（3本の基準）。
画風の基準: cooking/curry/art/trial/cut_01_color.py
外炎 #FF7A2F＋内炎 #FFD54A、線 #4A2C1A。
 (1) コンロの炎（俯瞰 stove_top_*／斜め45度 stove_45_*、弱・中・強）
 (2) 火加減アイコン icon_weak / icon_mid / icon_strong / icon_off（高さ72px前後）
使い方: python3 cooking/common/C-FIRE.py --out-dir cooking/common/out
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

POT_R = 130        # 俯瞰: 鍋底の半径の目安（炎の先がここに届けば「中」）
POT_H = 100        # 斜め45度: 鍋底の高さの目安（ごとく面から）

def stove_top(level):
    """俯瞰: ごとくの下の炎の輪。中心から外へ花びら状に並ぶ。"""
    cv = Cv(420, 420, 2); cx = cy = 210; r0 = 56
    L = {'weak': (30, 0), 'mid': (POT_R-r0, 0), 'strong': (POT_R-r0, 1)}[level]
    n = 14
    for k in range(n):
        a = 360*k/n; ln = L[0]*(1.0 if k % 2 == 0 else 0.78)
        w = 30 if level != 'strong' else 38
        bx = cx + r0*math.sin(math.radians(a)); by = cy - r0*math.cos(math.radians(a))
        draw_flame(cv, bx, by, w, ln, rot=a, off=(5, 4), lw=LW if level != 'weak' else 5)
    if L[1]:                                   # 強: 内側にもう1周して鍋底全体に当てる
        for k in range(8):
            a = 360*(k+0.5)/8; r1 = 22
            bx = cx + r1*math.sin(math.radians(a)); by = cy - r1*math.cos(math.radians(a))
            draw_flame(cv, bx, by, 30, 34, rot=a, off=(4, 3))
    im, (ox, oy) = cv.finish(); return im, (cx-ox, cy-oy)

def stove_45(level):
    """斜め45度: 楕円に並ぶ炎の輪（奥から手前の順に描く）。"""
    cv = Cv(520, 340, 2); cx, cy = 260, 230; rx, ry = 150, 50
    H, W = {'weak': (40, 38), 'mid': (POT_H, 44), 'strong': (POT_H+6, 56)}[level]
    ring = [(cx + rx*math.sin(2*math.pi*k/11), cy - ry*math.cos(2*math.pi*k/11), 1.0) for k in range(11)]
    if level == 'strong':
        ring += [(cx + 80*math.sin(2*math.pi*(k+0.5)/6), cy - 28*math.cos(2*math.pi*(k+0.5)/6), 0.92) for k in range(6)]
    for (x, y, sc) in sorted(ring, key=lambda t: t[1]):
        lean = (x-cx)/rx*0.5 if level == 'strong' else 0
        draw_flame(cv, x, y, W*sc, H*sc, lean=lean, off=(6, 5), lw=LW if level != 'weak' else 5)
    im, (ox, oy) = cv.finish(); return im, (cx-ox, cy-oy)

def icon(kind):
    """火加減アイコン（数値枠の中、高さ72px前後）。線は細部の3px。"""
    cv = Cv(120, 120, 8); bx, by = 60, 100
    if kind == 'weak':
        draw_flame(cv, bx, by, 28, 42, lw=3, dw=2, off=(2, 2))
    elif kind == 'mid':
        draw_flame(cv, bx, by, 38, 60, lw=3, dw=2, off=(3, 2.5))
    elif kind == 'strong':
        draw_flame(cv, bx-22, by, 24, 42, lw=3, dw=2, off=(2, 2), lean=-0.5)
        draw_flame(cv, bx+22, by, 24, 42, lw=3, dw=2, off=(2, 2), lean=0.5)
        draw_flame(cv, bx, by, 46, 72, lw=3, dw=2, off=(3.5, 3))
    else:                                       # off: 灰色の点線の輪郭＋斜線1本
        pts = flame_pts(bx, by, 38, 60)
        cv.dashed(pts, 5, 4, w=3, color=POT, closed=True)
        cv.stroke([(bx-30, by-66), (bx+30, by+2)], 4, POT)
    im, (ox, oy) = cv.finish(); return im, (bx-ox, by-oy)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out-dir', default='cooking/common/out')
    ap.add_argument('--font', default=None)       # 未使用（共通の引数）
    a = ap.parse_args(); os.makedirs(a.out_dir, exist_ok=True); items = []
    jobs = [(f'stove_top_{l}', lambda l=l: stove_top(l), '俯瞰のコンロの炎。基準点=バーナー中心。鍋底半径の目安 %dpx' % POT_R) for l in ('weak', 'mid', 'strong')]
    jobs += [(f'stove_45_{l}', lambda l=l: stove_45(l), '斜め45度のコンロの炎。基準点=炎の輪の中心（ごとく面）。鍋底の高さの目安 %dpx' % POT_H) for l in ('weak', 'mid', 'strong')]
    jobs += [(f'icon_{k}', lambda k=k: icon(k), '火加減アイコン。基準点=炎の根もと中央') for k in ('weak', 'mid', 'strong', 'off')]
    for name, fn, note in jobs:
        im, (ax, ay) = fn(); fname = f'C-FIRE_{name}.png'; im.save(os.path.join(a.out_dir, fname))
        items.append({'file': fname, 'width': im.width, 'height': im.height,
                      'anchor_xy': [round(ax), round(ay)], 'note': note})
    write_manifest(a.out_dir, 'C-FIRE', items, 'anchor_xy は画像左上からの基準点（px）。')

if __name__ == '__main__':
    main()
