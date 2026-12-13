"""絵コンテ用ラフ画ヘルパー（映像組織 絵コンテ規約 v1 準拠）。960x540・白背景・グレー線。"""
from PIL import Image, ImageDraw, ImageFont, ImageChops
W, H = 960, 540
GRAY = (130, 130, 130)
LIGHT = (200, 200, 200)
KOTSU = "#FFD54A"; CHUI = "#D9534F"; BROWN = "#4A2C1A"
FONT_PATH = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"

def font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except OSError:
        return ImageFont.load_default()

_STATE = {}
FIT_BOTTOM = 372   # 絵の下限（y 380 の少し上）

def new():
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    _safe_area(d)
    _guides(d)
    _STATE["blank"] = img.copy()
    _STATE["overlay"] = []
    return img, d

def _dotted_rect(d, box, fill=LIGHT, step=8, on=4):
    x0, y0, x1, y1 = box
    for x in range(int(x0), int(x1), step):
        d.line([(x, y0), (min(x+on, x1), y0)], fill=fill); d.line([(x, y1), (min(x+on, x1), y1)], fill=fill)
    for y in range(int(y0), int(y1), step):
        d.line([(x0, y), (x0, min(y+on, y1))], fill=fill); d.line([(x1, y), (x1, min(y+on, y1))], fill=fill)

TELOP_Y = (385, 440)   # テロップ段（ラフ座標）
SUB_Y = (450, 513)     # 字幕段
PIC_LIMIT = 380        # 絵はここまで
GUIDE = (170, 170, 170)

def _guides(d):
    """絵の下限線（y=380）、テロップ段・字幕段の薄い点線枠とラベル。"""
    for x in range(48, 912, 10):
        d.line([(x, PIC_LIMIT), (x+4, PIC_LIMIT)], fill=GUIDE)
    d.text((906, PIC_LIMIT-2), "絵はここまで", font=font(11), fill=GUIDE, anchor="rd")
    _dotted_rect(d, (48, TELOP_Y[0], 912, TELOP_Y[1]), fill=GUIDE)
    _dotted_rect(d, (48, SUB_Y[0], 912, SUB_Y[1]), fill=GUIDE)
    d.text((52, TELOP_Y[0]+3), "テロップ", font=font(11), fill=GUIDE, anchor="la")
    d.text((52, SUB_Y[0]+3), "字幕", font=font(11), fill=GUIDE, anchor="la")

def _safe_area(d):
    x0, y0, x1, y1 = int(W*.05), int(H*.05), int(W*.95), int(H*.95)
    step = 12
    for x in range(x0, x1, step):
        d.line([(x, y0), (min(x+6, x1), y0)], fill=LIGHT); d.line([(x, y1), (min(x+6, x1), y1)], fill=LIGHT)
    for y in range(y0, y1, step):
        d.line([(x0, y), (x0, min(y+6, y1))], fill=LIGHT); d.line([(x1, y), (x1, min(y+6, y1))], fill=LIGHT)

def _blend_rect(d, box, rgb, alpha, radius=0, outline=None):
    """半透明の塗り（RGBA 合成）。radius>0 で角丸。"""
    img = d._image
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    fill = tuple(rgb) + (int(255*alpha),)
    if radius:
        od.rounded_rectangle(box, radius=radius, fill=fill)
    else:
        od.rectangle(box, fill=fill)
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))
    if outline:
        if radius:
            d.rounded_rectangle(box, radius=radius, outline=outline, width=1)
        else:
            d.rectangle(box, outline=outline, width=1)

def text(d, xy, s, size=20, fill=GRAY, anchor="la"):
    d.text(xy, s, font=font(size), fill=fill, anchor=anchor)

FIRE_ORANGE = "#FF7A2F"; FIRE_YELLOW = "#FFD54A"
FIRE_CELL = 34   # 火加減アイコンの幅（枠内の文字の左）

def _flame(d, cx, base, w, h):
    """炎1つ（しずく形）。cx=中心x、base=下端y。外側 #FF7A2F・内側 #FFD54A。"""
    pts = [(0.5, 0), (0.72, 0.32), (0.92, 0.6), (0.82, 0.9), (0.5, 1.0), (0.18, 0.9), (0.08, 0.6), (0.28, 0.34)]
    def poly(sw, sh, dy=0):
        return [(cx - sw/2 + px*sw, base - sh + py*sh - dy) for px, py in pts]
    d.polygon(poly(w, h), fill=FIRE_ORANGE, outline=BROWN)
    d.polygon(poly(w*0.5, h*0.55), fill=FIRE_YELLOW)

def _fire_icon(d, x, cy, fire):
    """火加減アイコン（C-FIRE）。弱=小さい炎1つ、中=中くらい、強=大きい炎、止=炎に斜線。x=セル左端、cy=縦中心。"""
    cx = x + FIRE_CELL/2 - 2
    if fire == "弱":
        _flame(d, cx, cy + 9, 12, 16)
    elif fire == "中":
        _flame(d, cx, cy + 13, 18, 24)
    elif fire == "強":
        _flame(d, cx, cy + 15, 26, 30)
    elif fire == "止":
        _flame(d, cx, cy + 13, 18, 24)
        d.line([(cx - 14, cy + 14), (cx + 14, cy - 14)], fill=CHUI, width=4)
    else:
        raise ValueError(fire)

def num_box(d, s, size=24, fire=None):
    """左上の数値枠。fire=None|"弱"|"中"|"強"|"止" で枠内の文字の左に火加減アイコンを描く。"""
    _STATE.setdefault('overlay', []).append(lambda: _num_box(d, s, size, fire))

def _num_box(d, s, size=24, fire=None):
    """数値枠（左上）: 白の角丸枠＋#4A2C1A の枠（ラフ 2px＝本番 4px）＋#4A2C1A の文字（共通テンプレート v1.5）。"""
    f = font(size); x, y = int(W*.05)+10, int(H*.05)+10
    tx = x + 12 + (FIRE_CELL if fire else 0)
    bb = d.textbbox((tx, y+6), s, font=f)
    bottom = bb[3] + 8
    d.rounded_rectangle([x, y, bb[2]+12, bottom], radius=8, fill="white", outline=BROWN, width=2)
    if fire:
        _fire_icon(d, x + 8, (y + bottom) / 2, fire)
    d.text((tx, y+6), s, font=f, fill=BROWN)

def band(d, kind, s, row=0, size=26):
    _STATE.setdefault('overlay', []).append(lambda: _band(d, kind, s, row, size))

def _band(d, kind, s, row=0, size=26):
    """テロップ帯（字幕の上の段・中央）。kind: 'kotsu' | 'chui' | 'normal'。
    row=0 がテロップ段（y 385–440）内、row=1,2 はその上へ積む。"""
    f = font(size)
    tw = d.textlength(s, font=f); bw = max(tw + 50, 240); bh = size + 14
    cx = W // 2
    cy = (TELOP_Y[0] + TELOP_Y[1]) / 2
    cy -= row * (bh + 6)
    y0, y1 = cy - bh/2, cy + bh/2
    x0, x1 = cx - bw/2, cx + bw/2
    if kind == "kotsu":
        d.rectangle([x0, y0, x1, y1], fill=KOTSU); d.text((cx, cy), s, font=f, fill="black", anchor="mm")
    elif kind == "chui":
        d.rectangle([x0, y0, x1, y1], fill=CHUI); d.text((cx, cy), s, font=f, fill="white", anchor="mm")
    else:
        _blend_rect(d, [x0, y0, x1, y1], (255, 255, 255), 0.9, outline=LIGHT)
        d.text((cx, cy), s, font=f, fill=BROWN, anchor="mm")

def split_subtitle(s):
    """文末の「。」を除き、15字を超えるときは句読点で2行に分ける。"""
    s = s.rstrip("。")
    if len(s) <= 15:
        return [s]
    cands = []
    for i, ch in enumerate(s[:-1]):
        if ch in "、。":
            a, b = s[:i+1], s[i+1:]
            cands.append((abs(len(a)-len(b)), a, b))
    ok = [c for c in cands if len(c[1]) <= 15 and len(c[2]) <= 15]
    if ok:
        c = min(ok); return [c[1].rstrip("。"), c[2]]
    if cands:
        c = min(cands); return [c[1].rstrip("。"), c[2]]
    h = len(s)//2
    return [s[:h], s[h:]]

def subtitle(d, s, size=24, lines=None):
    _STATE.setdefault('overlay', []).append(lambda: _subtitle(d, s, size, lines))

def _subtitle(d, s, size=24, lines=None):
    """字幕段（y 450–513）中央。#4A2C1A 60%の角丸帯＋白文字＋#4A2C1A 縁取り。lines で行を明示可。"""
    lines = lines or split_subtitle(s)
    f = font(size)
    lh = size + 4
    tw = max(d.textlength(l, font=f) for l in lines)
    bw = tw + 40; bh = lh*len(lines) + 12
    cx = W // 2
    y1 = SUB_Y[1]; y0 = y1 - bh
    y0 = max(y0, TELOP_Y[1] + 3)
    _blend_rect(d, [cx - bw/2, y0, cx + bw/2, y1], (0x4A, 0x2C, 0x1A), 0.6, radius=10)
    for i, l in enumerate(lines):
        d.text((cx, y0 + 6 + lh*i + lh/2), l, font=f, fill="white", anchor="mm", stroke_width=2, stroke_fill=BROWN)

def title_center(d, s, size=44, y=None):
    _STATE.setdefault('overlay', []).append(lambda: _title_center(d, s, size, y))

def _title_center(d, s, size=44, y=None):
    d.text((W//2, H//2 if y is None else y), s, font=font(size), fill="white", anchor="mm", stroke_width=4, stroke_fill=BROWN)

def frame_box(d, box, label):
    """描かない素材（ロゴ等）の枠。"""
    d.rectangle(box, outline=GRAY, width=2)
    d.text(((box[0]+box[2])/2, (box[1]+box[3])/2), label, font=font(18), fill=GRAY, anchor="mm")

def arrow(d, p0, p1, width=3):
    import math
    d.line([p0, p1], fill=GRAY, width=width)
    a = math.atan2(p1[1]-p0[1], p1[0]-p0[0]); L = 14
    for s in (2.6, -2.6):
        d.line([p1, (p1[0]+L*math.cos(a+s), p1[1]+L*math.sin(a+s))], fill=GRAY, width=width)

def _fit(img):
    """被写体（線画）が y=372 を超えるときは、縮めて y 372 以内に収める。"""
    blank = _STATE.get("blank")
    if blank is None:
        return
    bb = ImageChops.difference(img, blank).getbbox()
    if not bb:
        return
    x0, y0, x1, y1 = bb
    if y1 <= FIT_BOTTOM:
        return
    cb = blank.crop(bb)
    msk = ImageChops.difference(img.crop(bb), cb).convert("L").point(lambda v: 255 if v else 0)
    clean = Image.new("RGB", (x1-x0, y1-y0), "white")
    clean.paste(img.crop(bb), (0, 0), msk)
    h = y1 - y0
    if h <= FIT_BOTTOM - 60:
        # 縮めずに上へ移す（下端を y 372 に合わせる）
        sc = 1.0
        small = clean
        nw, nh = x1 - x0, h
        nx, ny = x0, FIT_BOTTOM - h
        if ny > y0:
            return
    else:
        sc = (FIT_BOTTOM - 60) / h
        crop = clean
        nw, nh = max(1, int((x1-x0)*sc)), max(1, int(h*sc))
        small = crop.resize((nw, nh), Image.LANCZOS)
        nx, ny = (x0 + x1)//2 - nw//2, 60
    layer = Image.new("RGB", img.size, "white")
    layer.paste(small, (nx, ny))
    # 元の絵を消して（blank に戻し）、縮めた絵を暗い方で重ねる
    img.paste(blank.crop(bb), bb[:2])
    img.paste(ImageChops.darker(img, layer))
    _STATE["fit_scale"] = sc if sc < 1 else 0.999

def finish(img, d, cut, start, end, path):
    """被写体を y 372 以内に収め、テロップ・字幕を重ねて、右下に cut_XX / m:ss–m:ss を入れて保存。"""
    _STATE["fit_scale"] = 1.0
    _fit(img)
    for fn in _STATE.get("overlay", []):
        fn()
    _STATE["overlay"] = []
    text(d, (int(W*.95)-6, int(H*.95)-6), f"cut_{cut:02d} / {start}–{end}", size=16, fill=GRAY, anchor="rd")
    img.save(path)
    fs = _STATE["fit_scale"]
    if fs < 1.0:
        print(f"cut_{cut:02d} " + ("moved up" if fs > 0.998 else f"scaled {fs:.2f}"))
