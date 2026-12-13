#!/usr/bin/env python3
"""カット1 ラフ画（単体スクリプト）。標準ライブラリと Pillow のみ。
使い方: python3 cut_01_standalone.py --font /path/to/font.ttf --out cut_01.png
960x540・白背景・グレー線画。内部は3倍で描いて縮小（線端を丸く見せるため）。"""
import argparse, math, random
from PIL import Image, ImageDraw, ImageFont

random.seed(2026)
W, H, S = 960, 540, 3
GRAY = (130, 130, 130); LIGHT = (200, 200, 200); GUIDE = (170, 170, 170)
BROWN = (0x4A, 0x2C, 0x1A)

FONT = None
def font(size):
    if FONT:
        return ImageFont.truetype(FONT, int(size * S))
    return ImageFont.load_default()

def P(p): return (p[0] * S, p[1] * S)

def line(d, pts, w=2, fill=GRAY):
    pts = [P(p) for p in pts]
    d.line(pts, fill=fill, width=int(w * S))
    r = w * S / 2   # 丸い線端・つなぎ目
    for x, y in (pts[0], pts[-1]) if len(pts) == 2 else pts:
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

def ellipse(d, box, w=2, fill=GRAY):
    x0, y0, x1, y1 = box
    d.ellipse((x0*S, y0*S, x1*S, y1*S), outline=fill, width=int(w*S))

def arc_pts(cx, cy, rx, ry, a0, a1, n=60):
    return [(cx + rx*math.cos(math.radians(a0+(a1-a0)*i/n)),
             cy + ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]

def smooth(pts, closed=True, n=12):
    """Catmull-Rom で滑らかな曲線の点列に。"""
    out = []; m = len(pts)
    rng = range(m) if closed else range(m-1)
    for i in rng:
        p0 = pts[(i-1) % m] if closed or i > 0 else pts[i]
        p1 = pts[i]; p2 = pts[(i+1) % m]
        p3 = pts[(i+2) % m] if closed or i+2 < m else p2
        for k in range(n):
            t = k / n
            out.append(tuple(0.5*((2*p1[j]) + (-p0[j]+p2[j])*t +
                (2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t + (-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t**3) for j in (0, 1)))
    if closed: out.append(out[0])
    else: out.append(pts[-1])
    return out

def dotted_line(d, p0, p1, fill, on=4, off=4, w=1):
    L = math.dist(p0, p1); n = int(L // (on+off)) + 1
    for i in range(n):
        a = i*(on+off); b = min(a+on, L)
        if a >= L: break
        f = lambda s: (p0[0]+(p1[0]-p0[0])*s/L, p0[1]+(p1[1]-p0[1])*s/L)
        d.line([P(f(a)), P(f(b))], fill=fill, width=int(w*S))

def dotted_rect(d, box, fill, on=4, off=4):
    x0, y0, x1, y1 = box
    for a, b in (((x0,y0),(x1,y0)), ((x0,y1),(x1,y1)), ((x0,y0),(x0,y1)), ((x1,y0),(x1,y1))):
        dotted_line(d, a, b, fill, on, off)

def text(d, xy, s, size, fill=GRAY, anchor="la", **kw):
    d.text(P(xy), s, font=font(size), fill=fill, anchor=anchor, **kw)

def main():
    global FONT
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", default=None)
    ap.add_argument("--out", default="cut_01.png")
    a = ap.parse_args()
    FONT = a.font
    jp = bool(FONT)
    L = (lambda j, e: j if jp else e)

    img = Image.new("RGB", (W*S, H*S), "white")
    d = ImageDraw.Draw(img)

    # --- ガイド ---
    dotted_rect(d, (48, 27, 912, 513), LIGHT, 6, 6)                 # セーフエリア
    dotted_line(d, (48, 380), (912, 380), GUIDE, 4, 4)              # 絵はここまで
    text(d, (908, 377), L("絵はここまで", "picture limit"), 11, GUIDE, "rd")
    dotted_rect(d, (48, 385, 912, 440), GUIDE)                      # テロップ段
    dotted_rect(d, (48, 450, 912, 513), GUIDE)                      # 字幕段
    text(d, (52, 388), L("テロップ", "telop"), 11, GUIDE, "la")
    text(d, (52, 453), L("字幕", "subtitle"), 11, GUIDE, "la")

    # --- 皿（斜め45度の楕円）---
    cx, cy = 480, 300
    ellipse(d, (cx-240, cy-75, cx+240, cy+75), 3)                   # 外縁 x240-720 y225-375
    ellipse(d, (cx-200, cy-58, cx+200, cy+58), 2)                   # 内側の縁

    # --- ご飯（左・こんもり）---
    rice = smooth([(305,300),(325,268),(375,252),(430,258),(462,282),(458,318),(420,340),(360,342),(318,326)])
    line(d, rice, 2)
    line(d, smooth([(335,285),(370,272),(410,276)], False), 1.5)    # 米の盛り線
    line(d, smooth([(345,308),(385,298),(430,304)], False), 1.5)

    # --- カレー（右）---
    curry = smooth([(478,290),(500,266),(550,256),(612,260),(656,282),(662,312),(630,336),(570,344),(510,338),(480,318)])
    line(d, curry, 2.5)
    # じゃがいも（角丸の多角形）
    line(d, smooth([(520,285),(545,278),(562,292),(552,312),(528,314),(514,300)]), 1.8)
    # にんじん（楕円＋斜めの輪切り線）
    ellipse(d, (585, 280, 625, 305), 1.8)
    line(d, [(595,293),(615,293)], 1.2)
    # 肉（ごろっとした塊）
    line(d, smooth([(560,320),(585,314),(608,320),(604,334),(576,336),(560,330)]), 1.8)
    line(d, smooth([(497,314),(512,308),(526,318),(514,328),(500,326)]), 1.8)

    # --- スプーン（皿の右手前）---
    sp = smooth([(630,366),(642,359),(662,359),(672,366),(662,373),(642,373)])
    line(d, sp, 2)
    line(d, [(672,364),(712,367)], 2.5)                             # 柄
    line(d, [(672,369),(712,371)], 2.5)

    # --- 湯気（波線3本）---
    for x0 in (410, 480, 550):
        pts = [(x0 + 9*math.sin(i*0.9), 222 - i*7.2) for i in range(10)]
        line(d, smooth(pts, False, 8), 2)

    # --- 物の名前ラベル（線と重ならない位置）---
    text(d, (232, 292), L("ご飯", "rice"), 16, GRAY, "rm")
    text(d, (736, 270), L("カレー", "curry"), 16, GRAY, "lm")
    text(d, (726, 366), L("スプーン", "spoon"), 16, GRAY, "lm")
    text(d, (590, 182), L("湯気", "steam"), 16, GRAY, "lm")
    text(d, (760, 215), L("斜め45度", "45deg"), 16, GRAY, "la")

    # --- タイトル（白文字＋こげ茶縁取り）---
    title = L("3分でわかる 基本のカレー", "Basic Curry in 3 min")
    text(d, (480, 110), title, 44, "white", "mm", stroke_width=int(4*S), stroke_fill=BROWN)

    # --- カット表記 ---
    text(d, (906, 508), "cut_01 / 0:00-0:04", 12, GRAY, "rd")

    img = img.resize((W, H), Image.LANCZOS)
    img.save(a.out)

if __name__ == "__main__":
    main()
