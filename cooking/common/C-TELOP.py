#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C-TELOP: 共通素材（テロップ帯・数値枠・字幕帯・タイトル文字）  本番（カレーチーム担当）

料理動画シリーズ（3本共通）。共通テンプレート v1.5／字幕ルール v1 準拠。
すべての関数は 1920x1080 の透明 RGBA レイヤー（PIL.Image）を返す。
描画は 2 倍（3840x2160）で行い LANCZOS で縮小する。
フォントは IPAゴシックのみ（太字なし → 縁取りで強さを出す）。外部取得なし。

仕様の要点（座標は 1920x1080）
- タイトル: 白 #FFFFFF 文字＋#4A2C1A 縁 8px。既定 104px、center_y=230、横中央
- テロップ: 字幕の上の段 y770-880 の中央。帯は角丸 24px、1行 96px／2行 168px（上へ伸ばす）。
  文字 64px・1行15字まで。複数段は上へ 12px 間隔で積む（一番下の段が y770 の段）
    normal: 白帯(90%)＋#4A2C1A 文字／kotsu: #FFD54A 帯＋黒文字／chui: #D9534F 帯＋白文字
    （文字は同色 2px 縁で太らせる）。帯の左右余白は文字高さの約0.6倍
  2行にしたいときは text に "\\n" を入れる
- 字幕: 最下段 y900-1026 の中央。52px・白＋#4A2C1A 縁 5px・背景 #4A2C1A(60%) 角丸帯。
  行間 1.3 倍。2行のときは上へ伸ばす（y885 より上に出ない）。文末の「。」は関数側で外す
- 数値枠: 左上 x96-656, y54-194。白(85%)角丸 24px＋#4A2C1A 4px 枠、文字 48px #4A2C1A。
  火加減アイコン(C-FIRE_icon_<weak|mid|strong|off>.png)を文字の左に置く。
  画像が無ければ簡易の炎を描く。x656 を超える長さなら文字を縮める

使い方（ファイル名にハイフンがあるので importlib で読む）
    import importlib.util
    spec = importlib.util.spec_from_file_location("ctelop", "cooking/common/C-TELOP.py")
    ct = importlib.util.module_from_spec(spec); spec.loader.exec_module(ct)
    FONT = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
    L1 = ct.telop_layer([{"kind": "kotsu", "text": "ルウは火を止めて入れる"}], FONT)
    L2 = ct.subtitle_layer(["肉の色が変わったら、", "じゃがいもは水気を切り、"], FONT)
    L3 = ct.number_box_layer("中火で約3分", "mid", FONT, "cooking/common/out")
    L4 = ct.title_layer("3分でわかる 基本のカレー", FONT)
    frame = Image.alpha_composite(frame, L1)   # frame は 1920x1080 RGBA
CLI（サンプル出力）:
    python3 cooking/common/C-TELOP.py --font /usr/share/fonts/opentype/ipafont-gothic/ipag.ttf \\
        --out-dir cooking/common/out
"""
import argparse
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
S = 2  # 描画倍率
BROWN = (0x4A, 0x2C, 0x1A)
WHITE = (255, 255, 255)
DEFAULT_FONT = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"

KINDS = {
    "normal": {"band": (255, 255, 255, 230), "fg": BROWN, "edge": BROWN},
    "kotsu": {"band": (0xFF, 0xD5, 0x4A, 255), "fg": (0, 0, 0), "edge": (0, 0, 0)},
    "chui": {"band": (0xD9, 0x53, 0x4F, 255), "fg": WHITE, "edge": WHITE},
}


def _canvas():
    return Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))


def _down(img):
    return img.resize((W, H), Image.LANCZOS)


def _font(path, px):
    return ImageFont.truetype(path, int(round(px * S)))


def _tw(draw, text, font, stroke):
    return draw.textlength(text, font=font) / S + 2 * stroke


def _rr(draw, box, r, fill, outline=None, width=0):
    x0, y0, x1, y1 = [v * S for v in box]
    draw.rounded_rectangle((x0, y0, x1 - 1, y1 - 1), radius=r * S, fill=fill,
                           outline=outline, width=width * S)


def _text(draw, cx, cy, text, font, fill, stroke, stroke_fill, anchor="mm"):
    draw.text((cx * S, cy * S), text, font=font, fill=fill, anchor=anchor,
              stroke_width=int(stroke * S), stroke_fill=stroke_fill)


# ---------------------------------------------------------------- テロップ
def telop_layer(items, font_path, base_bottom=873):
    """items: [{"kind": "normal|kotsu|chui", "text": "..."}]（1〜3本、先頭が一番下）。"""
    layer = _canvas()
    d = ImageDraw.Draw(layer)
    bottom = base_bottom  # 1行帯 y777-873 が y770-880 の段の中央
    for it in items:
        st = KINDS[it["kind"]]
        lines = it["text"].split("\n")
        n = len(lines)
        size = 64
        # 画面からはみ出さないよう余白を含め 1840 以内に収める
        while True:
            f = _font(font_path, size)
            tw = max(_tw(d, ln, f, 2) for ln in lines)
            bw = tw + 2 * 0.6 * size
            if bw <= 1840 or size <= 32:
                break
            size -= 2
        bh = 96 if n == 1 else 168
        x0 = (W - bw) / 2
        _rr(d, (x0, bottom - bh, x0 + bw, bottom), 24, st["band"])
        pitch = 64 * 1.3
        cy0 = bottom - bh / 2 - (n - 1) * pitch / 2
        for i, ln in enumerate(lines):
            _text(d, W / 2, cy0 + i * pitch, ln, f, st["fg"], 2, st["edge"])
        bottom -= bh + 12
    return _down(layer)


# ---------------------------------------------------------------- 字幕
def subtitle_layer(lines, font_path):
    """lines: 1〜2行。文末の「。」は外す。"""
    lines = [ln.rstrip("。") for ln in lines][:2]
    n = len(lines)
    layer = _canvas()
    d = ImageDraw.Draw(layer)
    f = _font(font_path, 52)
    pitch = 52 * 1.3
    bottom = 1026
    bh = 96 if n == 1 else 141  # 2行は上へ伸ばす（y885 まで）
    tw = max(_tw(d, ln, f, 5) for ln in lines)
    bw = tw + 2 * 32
    x0 = (W - bw) / 2
    _rr(d, (x0, bottom - bh, x0 + bw, bottom), 24, BROWN + (153,))
    cy0 = bottom - bh / 2 - (n - 1) * pitch / 2
    for i, ln in enumerate(lines):
        _text(d, W / 2, cy0 + i * pitch, ln, f, WHITE, 5, BROWN)
    return _down(layer)


# ---------------------------------------------------------------- 炎（予備）
def _bez(p0, p1, p2, n=16):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in [i / n for i in range(n + 1)]]


def _flame_pts(x, y, w, h):
    pts = (_bez((0.5, 0.0), (0.55, 0.35), (0.95, 0.62)) +
           _bez((0.95, 0.62), (0.98, 1.0), (0.5, 1.0)) +
           _bez((0.5, 1.0), (0.02, 1.0), (0.05, 0.62)) +
           _bez((0.05, 0.62), (0.2, 0.5), (0.3, 0.3)) +
           _bez((0.3, 0.3), (0.35, 0.45), (0.4, 0.4)) +
           _bez((0.4, 0.4), (0.4, 0.2), (0.5, 0.0)))
    return [((x + px * w) * S, (y + py * h) * S) for px, py in pts]


def _fallback_icon(fire, size):
    """size x size の簡易炎アイコン（RGBA, 1倍）。"""
    layer = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    outer, inner = (0xE8, 0x5D, 0x2A), (0xFF, 0xD5, 0x4A)
    if fire == "weak":
        parts = [(0.3, 0.45, 0.4, 0.5)]
    elif fire == "mid":
        parts = [(0.17, 0.2, 0.66, 0.78)]
    elif fire == "strong":
        parts = [(0.0, 0.25, 0.4, 0.7), (0.6, 0.25, 0.4, 0.7), (0.2, 0.0, 0.6, 1.0)]
    else:
        parts = [(0.17, 0.2, 0.66, 0.78)]
        outer, inner = (0x9A, 0x9A, 0x9A), (0xCC, 0xCC, 0xCC)
    for (px, py, pw, ph) in parts:
        d.polygon(_flame_pts(px * size, py * size, pw * size, ph * size), fill=outer)
        d.polygon(_flame_pts((px + pw * 0.28) * size, (py + ph * 0.42) * size,
                             pw * 0.44 * size, ph * 0.52 * size), fill=inner)
    if fire == "off":
        d.line((0.12 * size * S, 0.12 * size * S, 0.88 * size * S, 0.92 * size * S),
               fill=(0xD9, 0x53, 0x4F), width=int(0.08 * size * S))
    return layer.resize((size, size), Image.LANCZOS)


def _fire_icon(fire, fire_dir, size):
    p = os.path.join(fire_dir or "", "C-FIRE_icon_%s.png" % fire)
    if fire_dir and os.path.exists(p):
        im = Image.open(p).convert("RGBA")
        bb = im.getchannel("A").getbbox()
        if bb:
            im = im.crop(bb)
        r = size / max(im.size)
        return im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
    return _fallback_icon(fire, size)


# ---------------------------------------------------------------- 数値枠
def number_box_layer(text, fire, font_path, fire_dir):
    X0, X1, Y0, BH = 96, 656, 54, 120
    PAD, ICON, GAP = 28, 88, 16
    layer = _canvas()
    d = ImageDraw.Draw(layer)
    icon = _fire_icon(fire, fire_dir, ICON) if fire else None
    iw = icon.width if icon else 0
    size = 48
    while True:
        f = _font(font_path, size)
        tw = d.textlength(text, font=f) / S
        bw = 2 * PAD + tw + (iw + GAP if icon else 0)
        if bw <= X1 - X0 or size <= 28:
            break
        size -= 1
    box = (X0, Y0, X0 + bw, Y0 + BH)
    _rr(d, box, 24, (255, 255, 255, 217), outline=BROWN + (255,), width=4)
    x = X0 + PAD
    if icon:
        layer.alpha_composite(icon.resize((icon.width * S, icon.height * S), Image.LANCZOS),
                              (int(x * S), int((Y0 + BH / 2 - icon.height / 2) * S)))
        x += iw + GAP
    _text(d, x + tw / 2, Y0 + BH / 2, text, f, BROWN, 0, BROWN)
    return _down(layer)


# ---------------------------------------------------------------- タイトル
def title_layer(text, font_path, size=104, center_y=230):
    layer = _canvas()
    d = ImageDraw.Draw(layer)
    f = _font(font_path, size)
    _text(d, W / 2, center_y, text, f, WHITE, 8, BROWN)
    return _down(layer)


# ---------------------------------------------------------------- CLI
def _measure(name, im):
    bb = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    print("%-26s x %4d-%4d  y %4d-%4d" % (name, bb[0], bb[2], bb[1], bb[3]))
    return bb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", default=DEFAULT_FONT)
    ap.add_argument("--out-dir", default="cooking/common/out")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    F, O = a.font, a.out_dir
    T = lambda k, t: telop_layer([{"kind": k, "text": t}], F)
    sub1 = subtitle_layer(["水を加えて沸騰させ、"], F)
    sub2 = subtitle_layer(["肉の色が変わったら、", "じゃがいもは水気を切り、"], F)
    L = {
        "normal": T("normal", "中火＝炎の先が鍋底に届く"),
        "kotsu": T("kotsu", "ルウは火を止めて入れる"),
        "chui": T("chui", "油はねに注意"),
        "kotsu3": telop_layer([{"kind": "kotsu", "text": "ルウは火を止めて入れる"},
                               {"kind": "kotsu", "text": "かき混ぜながら溶かす"},
                               {"kind": "kotsu", "text": "弱火で10分ことこと煮る"}], F),
        "subtitle1": sub1,
        "subtitle2": sub2,
        "number": number_box_layer("中火で約3分", "mid", F, O),
        "number_off": number_box_layer("火を止める", "off", F, O),
        "title": title_layer("3分でわかる 基本のカレー", F),
    }
    for k, im in L.items():
        im.save(os.path.join(O, "C-TELOP_%s.png" % k))
        _measure(k, im)
    long_t = T("normal", "竹串がすっと＝中まで火が通った")
    _measure("long15", long_t)
    # 確認用プレビュー: 3x3 のタイル（各 640x360）
    cream = (255, 248, 236, 255)
    nb = lambda t, f_: number_box_layer(t, f_, F, O)
    scenes = [
        [L["title"], sub1],
        [L["number"], L["normal"], sub2],
        [L["number_off"], L["kotsu"], sub1],
        [L["chui"], sub1],
        [L["kotsu3"], sub2],
        [long_t, subtitle_layer(["竹串がすっと通ったら、"], F)],
        [nb("弱火で約10分", "weak"), L["normal"], sub1],
        [nb("強火で約1分", "strong"), L["kotsu"], sub2],
        [telop_layer([{"kind": "normal", "text": "ルウ＝固形の\nカレーのもと"}], F), sub2],
    ]
    prev = Image.new("RGBA", (W, H), cream)
    for i, layers in enumerate(scenes):
        t = Image.new("RGBA", (W, H), cream)
        for ly in layers:
            t = Image.alpha_composite(t, ly)
        prev.paste(t.resize((640, 360), Image.LANCZOS), ((i % 3) * 640, (i // 3) * 360))
    prev.convert("RGB").save(os.path.join(O, "C-TELOP_preview.png"))


if __name__ == "__main__":
    main()
