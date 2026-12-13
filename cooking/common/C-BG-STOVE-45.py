#!/usr/bin/env python3
"""C-BG-STOVE-45: コンロの背景（斜め45度）とつまみ ON/OFF パーツ
カレー用 本番（3本の基準）。3本共通の共通素材。
画風の基準: cooking/curry/art/trial/cut_01_color.py（ユーザーがOKした画風）
標準ライブラリ＋Pillow のみ・1本で完結。
使い方: python3 cooking/common/C-BG-STOVE-45.py --out-dir cooking/common/out
出力: <out-dir>/C-BG-STOVE-45_<variant>.png と <out-dir>/C-BG-STOVE-45.json（manifest）"""
import argparse, json, math, os, random
from PIL import Image, ImageDraw, ImageChops

random.seed(2026)          # 乱数を使うならシード固定（現在は未使用）
S = 2                      # 1920座標 -> 4K（2倍）で描いて LANCZOS 縮小
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def dark(c, k=0.85): return tuple(int(round(v * k)) for v in c)
# パレット（これ以外の色は使わない。影は各色を15%暗くした色）
BG = hexc('FFF8EC'); LINE = hexc('4A2C1A'); YELLOW = hexc('FFD54A'); RED = hexc('D9534F')
WHITE = (255, 255, 255); POTC = hexc('9AA5B1'); BOARD = hexc('D9B48A'); PLATEC = WHITE
SKIN = hexc('F5CBA7'); FLAME = hexc('FF7A2F'); FLAME2 = hexc('FFD54A')
LW, DW = 6, 3              # 主線・細部（1920座標）

def arc(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx*math.cos(math.radians(a0 + (a1-a0)*i/n)),
             cy + ry*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]
def ell(cx, cy, rx, ry, rot=0, n=160):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(cx + rx*math.cos(2*math.pi*i/n)*c - ry*math.sin(2*math.pi*i/n)*s,
             cy + rx*math.cos(2*math.pi*i/n)*s + ry*math.sin(2*math.pi*i/n)*c) for i in range(n)]
def rrect(x0, y0, x1, y1, r):
    return (arc(x1-r, y0+r, r, r, -90, 0) + arc(x1-r, y1-r, r, r, 0, 90) +
            arc(x0+r, y1-r, r, r, 90, 180) + arc(x0+r, y0+r, r, r, 180, 270))
def capsule(p0, p1, w):
    th = math.degrees(math.atan2(p1[1]-p0[1], p1[0]-p0[0])); r = w/2
    return arc(p1[0], p1[1], r, r, th-90, th+90) + arc(p0[0], p0[1], r, r, th+90, th+270)
def xf(pts, tx=0, ty=0, ang=0, sx=1, sy=1):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    out = []
    for x, y in pts:
        x *= sx; y *= sy
        out.append((x*c - y*s + tx, x*s + y*c + ty))
    return out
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
    # ---- 保存 ----
    def save_bg(s, path):
        s.img.convert('RGB').resize((s.w, s.h), Image.LANCZOS).save(path)
        return dict(width=s.w, height=s.h)
    def save_part(s, path, margin=3):
        bb = s.img.getchannel('A').getbbox()
        x0 = max(0, bb[0]//S - margin); y0 = max(0, bb[1]//S - margin)
        x1 = min(s.w, -(-bb[2]//S) + margin); y1 = min(s.h, -(-bb[3]//S) + margin)
        im = s.img.crop((x0*S, y0*S, x1*S, y1*S)).resize((x1-x0, y1-y0), Image.LANCZOS)
        im.save(path)
        return dict(width=x1-x0, height=y1-y0, ox=x0, oy=y0)

def rel(info, x, y):
    return [round(x - info['ox'], 1), round(y - info['oy'], 1)]

def parse_out():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out-dir', default='cooking/common/out')
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    return a.out_dir

def write_manifest(out_dir, asset_id, note, variants):
    data = dict(id=asset_id, status='カレー用 本番（3本の基準）', note=note, variants=variants)
    with open(os.path.join(out_dir, asset_id + '.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def variant(info, fname, rgba, **extra):
    d = dict(file=fname, width=info['width'], height=info['height'], rgba=rgba)
    d.update(extra); return d


KR = 46   # つまみの半径

def knob(a, cx, cy, on):
    """つまみ（手前に向いた円柱）。OFF=つまみの印が上、ON=印が左を向き、炎色の点がつく。"""
    cyl = capsule((cx, cy-14), (cx, cy), 2*KR)
    a.shape(cyl, dark(WHITE), dark(WHITE, 0.85), off=(6, 5), outline=True, shading=False)
    face = ell(cx, cy, KR, KR, 0, 90)
    a.shape(face, WHITE, dark(WHITE), hl=(cx-22, cy-24, 11, 5, -35), off=(8, 7))
    a.stroke(ell(cx, cy, KR*0.58, KR*0.58, 0, 60), DW, closed=True)
    ang = math.radians(180 if on else -90)
    tip = (cx + KR*0.82*math.cos(ang), cy + KR*0.82*math.sin(ang))
    a.stroke([(cx, cy), tip], LW)

def main():
    out = parse_out()
    a = Art(1920, 1080, BG)
    # 前面（手前の面）→ 天板 の順
    front = rrect(340, 604, 1580, 750, 36)
    a.shadow_of([front], off=(10, 8))
    a.shape(front, POTC, dark(POTC), off=(24, 18), hl=(400, 640, 48, 12, -10))
    top = rrect(340, 118, 1580, 648, 70)
    a.shape(top, WHITE, dark(WHITE), off=(26, 20), hl=(420, 180, 50, 16, -20))
    bx, by = 960, 485
    a.shape(ell(bx, by, 330, 122), dark(WHITE), dark(WHITE, 0.85), off=(18, 10), line_w=DW)
    a.shape(ell(bx, by, 124, 46), POTC, dark(POTC), off=(10, 6), hl=(bx-55, by-22, 24, 7, -10))
    for i in range(12):
        t = math.radians(i*30)
        a.shape(ell(bx + 88*math.cos(t), by + 33*math.sin(t), 10, 5, 0, 24), dark(POTC), dark(POTC, 0.85),
                line_w=DW, shading=False)
    for ang in (30, 150, 210, 330):
        t = math.radians(ang)
        p0 = (bx + 100*math.cos(t), by + 38*math.sin(t)); p1 = (bx + 296*math.cos(t), by + 108*math.sin(t))
        a.shape(capsule(p0, p1, 34), POTC, dark(POTC), off=(6, 5))
    ring = ell(bx, by, 300, 111); inner = ell(bx, by, 262, 96)
    a.shape(ring, POTC, dark(POTC), holes=[inner], off=(8, 6), hl=(bx-198, by-60, 30, 7, -18))
    # つまみの土台（つまみ本体は別パーツ）
    kx, ky = 1400, 688
    a.shape(ell(kx, ky, KR+12, KR+12, 0, 90), dark(POTC), dark(POTC, 0.85), line_w=DW, off=(4, 3))
    for deg in (-90, -75, -60, -45, -30, -15, 0):   # 目盛り（OFF=上から ON=左…は目盛りのみ）
        pass
    for deg in (180, 195, 210, 225, 240, 255, 270):
        t = math.radians(deg)
        a.stroke([(kx + (KR+20)*math.cos(t), ky + (KR+20)*math.sin(t)), (kx + (KR+30)*math.cos(t), ky + (KR+30)*math.sin(t))], DW)
    info = a.save_bg(f'{out}/C-BG-STOVE-45_bg.png')
    variants = {'bg': variant(info, 'C-BG-STOVE-45_bg.png', False,
                              pot_base_center=[bx, by], burner_ellipse=dict(cx=bx, cy=by, rx=300, ry=111),
                              knob_center=[kx, ky], safe_area=[480, 160, 1440, 750])}
    for name, on in (('knob_off', False), ('knob_on', True)):
        k = Art(300, 300)
        # 土台の影を避けるため両差分で同じ描き方・同じ大きさ
        knob(k, 150, 150, on)
        if on:
            k.shape(ell(150 - KR*0.55, 150 - 14, 7, 7, 0, 24), FLAME, dark(FLAME), line_w=DW, shading=False)
        ki = k.save_part(f'{out}/C-BG-STOVE-45_{name}.png')
        variants[name] = variant(ki, f'C-BG-STOVE-45_{name}.png', True,
                                 anchor=rel(ki, 150, 150), anchor_name='つまみの中心→背景の knob_center に合わせる')
    write_manifest(out, 'C-BG-STOVE-45', '背景は不透明 RGB。つまみ ON/OFF は同じ大きさの RGBA パーツ。', variants)

if __name__ == '__main__':
    main()
