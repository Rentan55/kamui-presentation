#!/usr/bin/env python3
"""C-POT: 両手鍋（top/45/lid_top/lid_45）
カレー用 本番（3本の基準）。3本共通の共通素材。
画風の基準: cooking/curry/art/trial/cut_01_color.py（ユーザーがOKした画風）
標準ライブラリ＋Pillow のみ・1本で完結。
使い方: python3 cooking/common/C-POT.py --out-dir cooking/common/out
出力: <out-dir>/C-POT_<variant>.png と <out-dir>/C-POT.json（manifest）"""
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


def handles_top(a, cx, cy, R, L=205):
    hs = []
    for sgn in (-1, 1):
        x_in = cx + sgn*(R-14); x_out = cx + sgn*(R+L)
        hp = rrect(min(x_in, x_out), cy-34, max(x_in, x_out), cy+34, 34)
        hole = ell(cx + sgn*(R+L-50), cy, 16, 16, 0, 40)
        hs.append((hp, hole))
    return hs

def pot_top(out):
    a = Art(1400, 900); cx, cy, R = 700, 450, 280
    hs = handles_top(a, cx, cy, R)
    a.shadow_of([ell(cx, cy, R, R)] + [h for h, _ in hs], off=(14, 18))
    for sgn, (hp, hole) in zip((-1, 1), hs):
        a.shape(hp, POTC, dark(POTC), holes=[hole], off=(10, 9), hl=(cx+sgn*(R+60), cy-16, 26, 7, 0))
    body = ell(cx, cy, R, R)
    a.shape(body, POTC, dark(POTC), off=(22, 20), hl=(cx-196, cy-196, 34, 10, -45))
    cav = ell(cx, cy, R-34, R-34)
    a.shape(cav, dark(POTC), dark(POTC, 0.85), off=(0, 0), shading=False, line_w=DW)
    a.stroke(ell(cx, cy, R-34-70, R-34-70), DW, color=LINE, closed=True) if False else None
    info = a.save_part(f'{out}/C-POT_top.png')
    return variant(info, 'C-POT_top.png', True, anchor=rel(info, cx, cy), anchor_name='鍋の中心（C-BG-STOVE-TOP の pot_center に合わせる）',
                   contents_ellipse=dict(cx=rel(info, cx, cy)[0], cy=rel(info, cx, cy)[1], rx=R-34, ry=R-34),
                   handle_hold_points=[rel(info, cx-(R+120), cy), rel(info, cx+(R+120), cy)],
                   note='中身なし。持ち手は左右。')

def lid_top(out):
    a = Art(1400, 900); cx, cy, R = 700, 450, 292
    a.contact(cx+14, cy+18, R, R)
    lid = ell(cx, cy, R, R)
    a.shape(lid, POTC, dark(POTC), off=(22, 20), hl=(cx-200, cy-200, 34, 10, -45))
    a.stroke(ell(cx, cy, R-34, R-34), DW, closed=True)
    knob = ell(cx, cy, 50, 50)
    a.shape(knob, POTC, dark(POTC), off=(10, 9), hl=(cx-22, cy-24, 12, 6, -35))
    a.stroke(ell(cx, cy, 28, 28), DW, closed=True)
    info = a.save_part(f'{out}/C-POT_lid_top.png')
    return variant(info, 'C-POT_lid_top.png', True, anchor=rel(info, cx, cy), anchor_name='ふたの中心（鍋 top の anchor に重ねる）',
                   radius=R)

POT45 = dict(cx=700, cy=330, rx=270, ry=100, H=200)

def handles45(a, cx, cy, rx, L=175):
    hs = []
    for sgn in (-1, 1):
        x_in = cx + sgn*(rx-14); x_out = cx + sgn*(rx+L)
        hp = rrect(min(x_in, x_out), cy+8, max(x_in, x_out), cy+48, 20)
        hole = ell(cx + sgn*(rx+L-40), cy+28, 12, 9, 0, 40)
        hs.append((hp, hole))
    return hs

def pot_45(out):
    a = Art(1400, 900); g = POT45; cx, cy, rx, ry, H = g['cx'], g['cy'], g['rx'], g['ry'], g['H']
    a.contact(cx+10, cy+H+ry-14, rx+24, ry*0.5)
    hs = handles45(a, cx, cy, rx)
    for hp, hole in hs:
        a.shape(hp, POTC, dark(POTC), holes=[hole], off=(8, 7), line_w=LW)
    body = arc(cx, cy, rx, ry+H*0, 180, 360, 40)[::-1] if False else None
    body = arc(cx, cy+H, rx, ry, 0, 180, 40) + arc(cx, cy, rx, ry, 180, 360, 40)
    a.shape(body, POTC, dark(POTC), off=(24, 18), hl=(cx-rx*0.66, cy+H*0.58, 14, 56, 0))
    a.stroke(arc(cx, cy+66, rx, ry, 0, 180, 40), DW)
    rim = ell(cx, cy, rx, ry)
    a.shape(rim, POTC, dark(POTC), off=(10, 8), hl=(cx-rx*0.66, cy-ry*0.55, 30, 8, -25))
    cav = ell(cx, cy+4, rx-32, ry-14)
    a.shape(cav, dark(POTC), dark(POTC, 0.85), shading=False, line_w=DW)
    info = a.save_part(f'{out}/C-POT_45.png')
    ax, ay = rel(info, cx, cy)
    return variant(info, 'C-POT_45.png', True, anchor=[ax, ay], anchor_name='リム（口）の楕円の中心（C-BG-STOVE-45 の pot_base_center は鍋の底の中心＝anchor の下 %d px）' % H,
                   contents_ellipse=dict(cx=ax, cy=round(ay+4, 1), rx=rx-32, ry=ry-14),
                   handle_hold_points=[rel(info, cx-(rx+110), cy+28), rel(info, cx+(rx+110), cy+28)],
                   base_center=rel(info, cx, cy+H), note='中身なし。持ち手は左右。')

def lid_45(out):
    a = Art(1400, 900); g = POT45; cx, cy = g['cx'], g['cy']; R, ry, Hd = g['rx']+12, g['ry']+4, 84
    a.contact(cx+10, cy+ry-6, R+14, ry*0.5) if False else None
    low = arc(cx, cy, R, ry, 0, 180, 40)                                      # 右→左（下側のふち）
    dome = [(cx - R*math.cos(math.radians(u)), cy - Hd*math.sin(math.radians(u))) for u in range(0, 181, 5)]
    stem = rrect(cx-16, cy-Hd-22, cx+16, cy-Hd+8, 8)
    a.shape(stem, POTC, dark(POTC), off=(6, 5), line_w=DW)
    a.shape(low + dome, POTC, dark(POTC), off=(22, 16), hl=(cx-R*0.55, cy-Hd*0.62, 44, 9, -18))
    a.stroke(arc(cx, cy, R, ry, 180, 360, 40), DW)
    kb = ell(cx, cy-Hd-26, 36, 24)
    a.shape(kb, POTC, dark(POTC), off=(8, 6), hl=(cx-14, cy-Hd-32, 11, 5, -20))
    info = a.save_part(f'{out}/C-POT_lid_45.png')
    return variant(info, 'C-POT_lid_45.png', True, anchor=rel(info, cx, cy), anchor_name='ふたのふちの楕円の中心（鍋 45 の anchor に重ねる）',
                   rx=R, ry=ry)

def main():
    out = parse_out()
    v = {'top': pot_top(out), 'lid_top': lid_top(out), '45': pot_45(out), 'lid_45': lid_45(out)}
    write_manifest(out, 'C-POT', '両手鍋 #9AA5B1。中身は描かない（カレー側が contents_ellipse に描く）。持ち手は左右。top と lid_top は anchor（中心）を重ねる。45 と lid_45 は anchor（リムの中心）を重ねる。', v)

if __name__ == '__main__':
    main()
