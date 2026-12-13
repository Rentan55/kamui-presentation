#!/usr/bin/env python3
"""C-PLATE: 皿（平皿・深皿・カレー皿 × 俯瞰・斜め45度）
カレー用 本番（3本の基準）。3本共通の共通素材。
画風の基準: cooking/curry/art/trial/cut_01_color.py（ユーザーがOKした画風）
標準ライブラリ＋Pillow のみ・1本で完結。
使い方: python3 cooking/common/C-PLATE.py --out-dir cooking/common/out
出力: <out-dir>/C-PLATE_<variant>.png と <out-dir>/C-PLATE.json（manifest）"""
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


def flat_top(a, cx, cy, rx, ry, kwell=0.80):
    a.contact(cx+14, cy+20, rx, ry)
    k = min(rx, ry)
    a.shape(ell(cx, cy, rx, ry), WHITE, dark(WHITE), off=(22, 20), hl=(cx-rx*0.66, cy-ry*0.66, 0.15*k, 0.05*k, -45))
    a.stroke(ell(cx, cy-3, rx*kwell, ry*kwell), DW, closed=True)
    return dict(cx=cx, cy=cy-3, rx=round(rx*kwell), ry=round(ry*kwell))

def flat_45(a, cx, cy, rx, ry, kwell=0.82):
    k = rx/480.0   # cut_01 の皿(480x178)と同じ形・同じ比率
    a.contact(cx+10*k, cy+ry-16*k, 470*k, 32*k)
    a.shape(ell(cx, cy, rx, ry), WHITE, dark(WHITE), off=(22*k, 20*k), hl=(cx-0.68*rx, cy-0.40*ry, 0.10*rx, 0.10*ry, 0))
    a.stroke(ell(cx, cy-4*k, rx*kwell, ry*0.73), DW, closed=True)
    return dict(cx=cx, cy=round(cy-4*k), rx=round(rx*kwell), ry=round(ry*0.73))

def deep_top(a, cx, cy, R=290):
    a.contact(cx+14, cy+20, R, R)
    a.shape(ell(cx, cy, R, R), WHITE, dark(WHITE), off=(22, 20), hl=(cx-0.68*R, cy-0.68*R, 40, 12, -45))
    a.shape(ell(cx, cy, R-56, R-56), dark(WHITE), dark(WHITE, 0.85), shading=False, line_w=DW)
    a.stroke(ell(cx, cy, R-140, R-140), DW, closed=True)
    return dict(cx=cx, cy=cy, rx=R-56, ry=R-56)

def deep_45(a, cx, cy, rx=290, ry=107, D=170):
    a.contact(cx+10, cy+D-10, rx*0.95, 34)
    body = arc(cx, cy, rx, D, 0, 180, 50) + arc(cx, cy, rx, ry, 180, 360, 50)
    a.shape(body, WHITE, dark(WHITE), off=(24, 18), hl=(cx-rx*0.64, cy+ry*0.9, 36, 9, 20))
    a.shape(ell(cx, cy, rx, ry), WHITE, dark(WHITE), off=(10, 8), hl=(cx-rx*0.66, cy-ry*0.55, 30, 8, -25))
    a.shape(ell(cx, cy+3, rx-44, ry-16), dark(WHITE), dark(WHITE, 0.85), shading=False, line_w=DW)
    return dict(cx=cx, cy=cy+3, rx=rx-44, ry=ry-16)

def curry_top(a, cx, cy, rx=552, ry=290):
    return flat_top(a, cx, cy, rx, ry, 0.82)

def curry_45(a, cx, cy):
    return flat_45(a, cx, cy, 480*1.15, 178*1.15, 395/480.0)

def main():
    out = parse_out()
    v = {}
    for name, fn, kw, note in (
        ('flat_top', flat_top, dict(rx=330, ry=330), '平皿・俯瞰'),
        ('flat_45', flat_45, dict(rx=330, ry=330*178/480.0), '平皿・斜め45度'),
        ('deep_top', deep_top, {}, '深皿・俯瞰'),
        ('deep_45', deep_45, {}, '深皿・斜め45度'),
        ('curry_top', curry_top, {}, 'カレー皿・俯瞰（楕円）'),
        ('curry_45', curry_45, {}, 'カレー皿・斜め45度（cut_01 の皿と同形・横幅1.15倍）')):
        a = Art(1500, 900)
        cx, cy = 750, 450
        well = fn(a, cx, cy, **kw) if kw else fn(a, cx, cy)
        info = a.save_part(f'{out}/C-PLATE_{name}.png')
        v[name] = variant(info, f'C-PLATE_{name}.png', True, note=note,
                          anchor=rel(info, cx, cy), anchor_name='皿の中心',
                          food_ellipse=dict(cx=rel(info, well['cx'], well['cy'])[0], cy=rel(info, well['cx'], well['cy'])[1],
                                            rx=well['rx'], ry=well['ry']))
    write_manifest(out, 'C-PLATE', '皿 #FFFFFF。food_ellipse=料理を盛る内側の楕円。接地影込み。', v)

if __name__ == '__main__':
    main()
