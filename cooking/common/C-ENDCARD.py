#!/usr/bin/env python3
"""C-ENDCARD エンディングカード（1920x1080 不透明）。カレー用 本番（3本の基準）。
画風の基準: cooking/curry/art/trial/cut_01_color.py
背景 #FFF8EC。上中央に C-LOGO（同じ描画コードをこのファイル内に持つ）、その下にシリーズ表記2行、
その下に他2本の料理名（y 560-740 の枠内、1行1品）。すべて y 760 より上（下は字幕の段）。
文字は白＋#4A2C1A の縁 8px。
使い方: python3 cooking/common/C-ENDCARD.py --out-dir cooking/common/out --font .../ipag.ttf
        [--dishes "基本の肉じゃが,基本のオムライス"] [--name C-ENDCARD_curry.png]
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

def draw_logo(font_path, width=560):
    """シリーズロゴ（RGBA、横幅 width px）。両手鍋＋時計（3分を指す針）のマーク＋文字。"""
    cv = Cv(660, 260, 4)
    # 接地影
    cv.contact_shadow(100, 182, 84, 9)
    # 鍋の両手（持ち手）
    for (x0, x1) in ((6, 30), (170, 194)):
        cv.shape(rrect_pts(x0, 96, x1, 114, 8, 6), POT, dark(POT), hl=False, off=(3, 3), line_w=LW)
    # 鍋本体
    cv.shape(rrect_pts(24, 76, 176, 176, 24), POT, dark(POT), off=(10, 9), hl_frac=(0.14, 0.20), hl_size=(0.05, 0.05))
    # ふた＋つまみ
    cv.shape(ell_pts(100, 50, 12, 9), POT, dark(POT), hl=False, off=(3, 3), line_w=LW)
    cv.shape(rrect_pts(16, 58, 184, 82, 12), POT, dark(POT), off=(8, 6), hl_frac=(0.15, 0.3), hl_size=(0.05, 0.12))
    # 時計（鍋の胴に重ねる）: 白い文字盤、赤い3分のくさび、3分を指す針
    ccx, ccy, cr = 100, 133, 38
    cv.contact_shadow(ccx+3, ccy+cr+2, cr*0.8, 5)
    cv.shape(ell_pts(ccx, ccy, cr, cr), WHITE, hexc('EDE6D6'), off=(5, 4), hl_frac=(0.22, 0.22), hl_size=(0.08, 0.06))
    a0, a1 = -90, -90 + 18*1                       # 3分 = 18度（1分=6度）
    wedge = [(ccx, ccy)] + [(ccx + (cr-6)*math.cos(math.radians(a0+(a1-a0)*k/12)),
                             ccy + (cr-6)*math.sin(math.radians(a0+(a1-a0)*k/12))) for k in range(13)]
    cv.solid(cv.mask_of(wedge), RED); cv.stroke(wedge, DW, closed=True)
    # 目盛り
    for k in range(12):
        a = math.radians(30*k-90); r1 = cr-12 if k % 3 == 0 else cr-8
        cv.stroke([(ccx+(cr-4)*math.cos(a), ccy+(cr-4)*math.sin(a)), (ccx+r1*math.cos(a), ccy+r1*math.sin(a))], 2.5)
    am = math.radians(a1)                          # 長針（3分）
    cv.stroke([(ccx, ccy), (ccx+(cr-9)*math.cos(am), ccy+(cr-9)*math.sin(am))], LW)
    cv.stroke([(ccx, ccy), (ccx, ccy-(cr-17))], LW)   # 短針（12時側）
    cv.shape(ell_pts(ccx, ccy, 4.5, 4.5), LINE, LINE, hl=False, off=(0, 0), line_w=2)
    # 文字（白＋こげ茶の縁 8px）
    d = ImageDraw.Draw(cv.img); f = ImageFont.truetype(font_path, 64*cv.S)
    for txt, y in (('3分でわかる', 88), ('基本の料理', 160)):
        d.text(cv.P((226, y)), txt, font=f, fill=WHITE+(255,), anchor='lm',
               stroke_width=8*cv.S, stroke_fill=LINE+(255,))
    im, _ = cv.finish(target_w=width); return im

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out-dir', default='cooking/common/out')
    ap.add_argument('--font', required=True)
    ap.add_argument('--dishes', default='基本の肉じゃが,基本のオムライス')
    ap.add_argument('--name', default='C-ENDCARD_curry.png')
    a = ap.parse_args(); os.makedirs(a.out_dir, exist_ok=True)
    S = 2; W, H = 1920, 1080
    logo = draw_logo(a.font, 560)
    base = Image.new('RGBA', (W, H), BG + (255,))
    base.alpha_composite(logo, ((W-logo.width)//2, 60))
    txt = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
    def line(s, y, size):
        d.text((W*S//2, y*S), s, font=ImageFont.truetype(a.font, size*S), fill=WHITE+(255,), anchor='mm',
               stroke_width=8*S, stroke_fill=LINE+(255,))
    line('シリーズ：', 350, 60); line('3分でわかる 基本の料理', 430, 60)
    dishes = [s.strip() for s in a.dishes.split(',') if s.strip()]
    ys = [(560+740)//2] if len(dishes) == 1 else [604 + (696-604)*i/(len(dishes)-1) for i in range(len(dishes))]
    for s, y in zip(dishes, ys): line(s, int(y), 68 if len(dishes) <= 2 else 52)
    base.alpha_composite(txt.resize((W, H), Image.LANCZOS))
    out = base.convert('RGB'); out.save(os.path.join(a.out_dir, a.name))
    bb = ImageChops.difference(out, Image.new('RGB', (W, H), BG)).getbbox()
    print('非背景色の範囲', bb); assert bb[3] < 760, 'y760 より下に描いている'
    write_manifest(a.out_dir, 'C-ENDCARD', [{'file': a.name, 'width': W, 'height': H, 'content_bbox': list(bb)}], '全面 1920x1080 不透明。')

if __name__ == '__main__':
    main()
