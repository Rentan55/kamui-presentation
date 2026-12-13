#!/usr/bin/env python3
"""C-KNIFE: 包丁（俯瞰・斜め45度）
カレー用 本番（3本の基準）。3本共通の共通素材。
画風の基準: cooking/curry/art/trial/cut_01_color.py（ユーザーがOKした画風）
標準ライブラリ＋Pillow のみ・1本で完結。
使い方: python3 cooking/common/C-KNIFE.py --out-dir cooking/common/out
出力: <out-dir>/C-KNIFE_<variant>.png と <out-dir>/C-KNIFE.json（manifest）"""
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


def blade_pts():
    return [(700, 226), (450, 226), (340, 226)] + smooth([(340, 226), (292, 240), (262, 270), (302, 292), (420, 312), (560, 326), (700, 332)], False, 12) + [(700, 332)]

def knife_top(out):
    a = Art(1400, 600)
    blade = xf(blade_pts(), 0, 0); handle = rrect(690, 245, 975, 313, 32)
    a.shadow_of([blade, handle], off=(12, 16))
    a.shape(blade, POTC, dark(POTC), off=(10, 14), hl=(470, 252, 70, 9, 4))
    a.stroke(smooth([(332, 266), (450, 290), (570, 304), (688, 308)], False), DW)
    a.shape(handle, RED, dark(RED), off=(10, 10), hl=(740, 262, 26, 7, 0))
    for x in (770, 835, 900):
        a.shape(ell(x, 279, 9, 9, 0, 24), WHITE, dark(WHITE), line_w=DW, shading=False)
    info = a.save_part(f'{out}/C-KNIFE_top.png')
    return variant(info, 'C-KNIFE_top.png', True, blade_tip=rel(info, 264, 268), handle_end=rel(info, 975, 279),
                   grip_center=rel(info, 830, 279), edge_line=[rel(info, 300, 282), rel(info, 700, 332)],
                   note='刃を左・刃先を下側（手前）に向けた向き。左右反転して使ってよい。')

def knife_45(out):
    a = Art(1400, 600)
    sy = 0.72; oy = 120
    def T(p): return xf(p, 0, oy, 0, 1, sy)
    blade = T(blade_pts())
    handle = T(rrect(690, 245, 975, 313, 32))
    hside = xf(T(rrect(690, 245, 975, 313, 32)), 0, 12)
    a.shadow_of([blade, hside], off=(10, 14))
    # 背（厚み）
    spine = [(700, 226), (500, 226), (340, 226), (292, 240), (264, 266)]
    ts = T(spine)
    strip = xf(ts, 0, -12) + ts[::-1]
    a.shape(strip, dark(POTC, 0.85), dark(POTC, 0.72), off=(0, 0), shading=False)
    a.shape(blade, POTC, dark(POTC), off=(10, 10), hl=(470, 246*sy+oy-8, 70, 7, 3))
    a.stroke(T(smooth([(332, 266), (450, 290), (570, 304), (688, 308)], False)), DW)
    a.shape(hside, dark(RED), dark(RED, 0.85), off=(0, 0), shading=False)
    a.shape(handle, RED, dark(RED), off=(10, 8), hl=(740, 262*sy+oy-2, 26, 6, 0))
    for x in (770, 835, 900):
        a.shape(ell(x, 279*sy+oy, 9, 7, 0, 24), WHITE, dark(WHITE), line_w=DW, shading=False)
    info = a.save_part(f'{out}/C-KNIFE_45.png')
    return variant(info, 'C-KNIFE_45.png', True, blade_tip=rel(info, 264, 268*sy+oy), handle_end=rel(info, 975, 279*sy+oy),
                   grip_center=rel(info, 830, 279*sy+oy), edge_line=[rel(info, 300, 282*sy+oy), rel(info, 700, 332*sy+oy)],
                   note='斜め45度（縦を0.72倍・背に厚みを付けた）。刃を左に向けた向き。')

def main():
    out = parse_out()
    write_manifest(out, 'C-KNIFE', '包丁（刃=#9AA5B1・柄=#D9534F）。基準点は PNG 内の座標。', {'top': knife_top(out), '45': knife_45(out)})

if __name__ == '__main__':
    main()
