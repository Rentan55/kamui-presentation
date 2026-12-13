"""絵コンテ ラフ画の共通描画ヘルパー（映像組織 絵コンテ規約 v2 準拠）。
ラフ画は 960x540（本番 1920x1080 の 1/2）。背景は白、被写体はグレー線。座標はすべてラフ座標。
使い方:
  import sys; sys.path.insert(0, <_tools のパス>); from rough import draw_cut
  draw_cut(out_path, 'cut_05', '0:30', '0:42',
           shapes=[('ellipse',(380,200,580,360),'玉ねぎ'), ('rect',(250,150,710,360),'まな板')],
           numeric=['中火 約2分'], telops=[('normal','玉ねぎはみじん切り'),('chui','包丁は猫の手で')],
           subtitle='玉ねぎはみじん切りに、／押さえる手は猫の手で',
           center_title=None, arrows=[((300,300),(400,300))], note='俯瞰', fire='中')

draw_cut(path, cut, start, end, shapes=(), telops=(), numeric=(), center_title=None,
         arrows=(), note=None, subtitle=None, fire=None, top_title=None)

画面の段組（ラフ座標）:
  主役エリア   x 240-720, y 80-380  : 絵（主役）はここに収める。ごく薄い点線でガイド表示。y 380 より下には置かない
  テロップ段   y 385-440（中央）     : telops。複数は下端 y 440 から上へ積む（1本目が一番下）。空なら点線枠＋「テロップ」ラベル
  字幕段       y 450-513（中央）     : subtitle。#4A2C1A 60% の角丸帯＋白文字（縁取り #4A2C1A）。
                                       '／' で2行に分け、2行時は文字を小さくして帯を上へ伸ばす。None なら点線枠＋「字幕」ラベル
  数値テロップ 左上 (本番 x96-656, y54-194 相当): numeric。1要素1行の四角枠
                                       fire 指定時は枠の左端に炎アイコン（高さ約40px）、文字はその右に寄る
  タイトル     上部横中央 (y 約 40-90)  : top_title。白文字＋#4A2C1A の太い縁取り
  カット情報   セーフエリア内の右上: 'cut_XX / m:ss–m:ss'
  構図メモ     左側 y 360 付近: note（例: 俯瞰 / 斜め45度）

引数:
  shapes: ('rect'|'ellipse'|'line'|'polygon', 座標, ラベル or None)  ※被写体はグレー線
  telops: [(kind, text)]  kind = normal(白帯90%・#4A2C1A文字) / kotsu(#FFD54A帯・黒文字) / chui(#D9534F帯・白文字)
  subtitle: 字幕の文字列。'／' があれば2行に分ける
  numeric: 左上の四角枠（数値テロップ）。空でも fire があれば枠を作ってアイコンだけ描く
  fire: None または '弱'|'中'|'強'|'止'。左上の数値枠の左端に炎の線画アイコン（線色 #FF7A2F）
        弱＝小さい炎1つ / 中＝中くらい1つ / 強＝大きい炎1つ＋左右に小さい炎 / 止＝炎の点線輪郭＋斜線1本
  top_title: 画面上部の横中央（y 約 40-90）に描く大きなタイトル。白文字＋#4A2C1A の太い縁取り
  center_title: 画面中央の大きな文字（互換のため残してある）
  arrows: カメラの動きやパンの向きを示す矢印（グレー）
  note: 構図メモ
"""
from PIL import Image, ImageDraw, ImageFont
W, H = 960, 540
FIRE = (0xFF, 0x7A, 0x2F)
FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
GUIDE = (200, 200, 200)
GUIDE_MAIN = (228, 228, 228)
GRAY = (130, 130, 130)
BROWN = (0x4A, 0x2C, 0x1A)
KOTSU = (0xFF, 0xD5, 0x4A)
CHUI = (0xD9, 0x53, 0x4F)

def f(size):
    return ImageFont.truetype(FONT, size)

def _dashed_rect(d, box, dash=8, gap=6, fill=(170, 170, 170)):
    x0, y0, x1, y1 = box
    for x in range(x0, x1, dash + gap):
        d.line([(x, y0), (min(x + dash, x1), y0)], fill=fill)
        d.line([(x, y1), (min(x + dash, x1), y1)], fill=fill)
    for y in range(y0, y1, dash + gap):
        d.line([(x0, y), (x0, min(y + dash, y1))], fill=fill)
        d.line([(x1, y), (x1, min(y + dash, y1))], fill=fill)

def _arrow(d, a, b):
    import math
    d.line([a, b], fill=GRAY, width=3)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (2.6, -2.6):
        d.line([b, (b[0] + 14 * math.cos(ang + s), b[1] + 14 * math.sin(ang + s))], fill=GRAY, width=3)

def _band(im, box, color, alpha, radius=10):
    """不透明度つきの角丸帯を合成する。"""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    layer = Image.new('RGBA', (x1 - x0 + 1, y1 - y0 + 1), (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle((0, 0, x1 - x0, y1 - y0), radius=radius,
                                            fill=tuple(color) + (int(255 * alpha),))
    im.alpha_composite(layer, (x0, y0))

def _guide(d, box, label):
    _dashed_rect(d, box, dash=6, gap=6, fill=GUIDE)
    d.text((box[0] + 6, box[1] + 4), label, font=f(12), fill=GUIDE)

def _flame_pts(cx, base, h, r):
    """雫形（上が尖り下が丸い）の輪郭点列。base は下端 y、h は全高、r は下の円の半径。"""
    import math
    cy = base - r
    D = cy - (base - h)
    phi = math.degrees(math.acos(r / D))
    pts = [(cx, base - h)]
    a = -90 + phi
    while a <= 270 - phi:
        pts.append((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
        a += 6
    pts.append((cx + r * math.cos(math.radians(270 - phi)), cy + r * math.sin(math.radians(270 - phi))))
    pts.append((cx, base - h))
    return pts

def _flame(d, cx, base, h, r, dotted=False, width=2):
    pts = _flame_pts(cx, base, h, r)
    if not dotted:
        d.line(pts, fill=FIRE, width=width, joint='curve')
        return
    import math
    dense = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 2))
        dense += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    for i in range(0, len(dense) - 3, 6):
        d.line(dense[i:i + 4], fill=FIRE, width=width)

def _fire_icon(d, kind, x, top):
    """x, top: アイコン領域（幅約48・高さ40）の左上。"""
    base = top + 40; cx = x + 24
    if kind == '弱':
        _flame(d, cx, base, 22, 7)
    elif kind == '中':
        _flame(d, cx, base, 32, 10)
    elif kind == '強':
        _flame(d, cx, base, 40, 11)
        _flame(d, cx - 19, base, 20, 5)
        _flame(d, cx + 19, base, 20, 5)
    elif kind == '止':
        _flame(d, cx, base, 32, 10, dotted=True)
        d.line([(cx - 14, base), (cx + 14, base - 34)], fill=FIRE, width=3)

def draw_cut(path, cut, start, end, shapes=(), telops=(), numeric=(), center_title=None, arrows=(), note=None, subtitle=None, fire=None, top_title=None):
    im = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    mx, my = int(W * 0.05), int(H * 0.05)
    _dashed_rect(d, (mx, my, W - mx, H - my))  # セーフエリア
    _dashed_rect(d, (240, 80, 720, 380), dash=4, gap=10, fill=GUIDE_MAIN)  # 主役エリア
    for kind, xy, label in shapes:
        if kind == 'rect': d.rectangle(xy, outline=GRAY, width=3)
        elif kind == 'ellipse': d.ellipse(xy, outline=GRAY, width=3)
        elif kind == 'line': d.line(xy, fill=GRAY, width=3)
        elif kind == 'polygon': d.polygon(xy, outline=GRAY, width=3)
        if label:
            x, y = xy[0], xy[1]
            if isinstance(x, tuple): x, y = x
            d.text((x + 6, y + 4), label, font=f(18), fill=GRAY)
    for a, b in arrows:
        _arrow(d, a, b)
    if numeric or fire:
        fs = f(22); lines = list(numeric)
        ix = 54 if fire else 0  # 炎アイコン分の左余白（アイコン幅48＋余白）
        tw_max = max((d.textlength(t, font=fs) for t in lines), default=0)
        w = tw_max + 20 + ix
        h = max(30 * len(lines) + 12, 54 if fire else 0)
        if fire and not lines: w = ix + 10
        d.rectangle((mx + 6, my + 6, mx + 6 + w, my + 6 + h), outline=BROWN, width=2, fill='white')
        if fire:
            _fire_icon(d, fire, mx + 12, my + 6 + (h - 40) // 2)
        ty0 = my + 12 + ((h - 30 * len(lines) - 12) // 2 if fire else 0)
        for i, t in enumerate(lines):
            d.text((mx + 16 + ix, ty0 + 30 * i), t, font=fs, fill=BROWN)
    if top_title:
        ft = f(40); tw = d.textlength(top_title, font=ft)
        d.text(((W - tw) / 2, 49), top_title, font=ft, fill='white', stroke_width=5, stroke_fill=BROWN)
    if center_title:
        ft = f(48); tw = d.textlength(center_title, font=ft)
        d.text(((W - tw) / 2, H / 2 - 30), center_title, font=ft, fill='white', stroke_width=4, stroke_fill=BROWN)

    # テロップ段（y 385-440）: 下端 440 から上へ積む
    if telops:
        y = 440
        ft = f(26); bh = 42
        for kind, text in telops:
            tw = d.textlength(text, font=ft)
            x0 = (W - tw) / 2 - 18; x1 = (W + tw) / 2 + 18; y0 = y - bh
            if kind == 'kotsu':
                _band(im, (x0, y0, x1, y), KOTSU, 1.0, 8); col = (0, 0, 0)
            elif kind == 'chui':
                _band(im, (x0, y0, x1, y), CHUI, 1.0, 8); col = (255, 255, 255)
            else:
                _band(im, (x0, y0, x1, y), (255, 255, 255), 0.9, 8); col = BROWN
                ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y), radius=8, outline=(215, 215, 215))
            ImageDraw.Draw(im).text((x0 + 18, y0 + (bh - 26) / 2 - 3), text, font=ft, fill=col)
            y = y0 - 6
    else:
        _guide(d, (200, 385, 760, 440), 'テロップ')

    # 字幕段（y 450-513）
    if subtitle:
        lines = subtitle.split('／')[:2] if '／' in subtitle else [subtitle]
        two = len(lines) == 2
        fs_size = 22 if two else 28
        fs = f(fs_size)
        lh = fs_size + 6
        tw = max(d.textlength(t, font=fs) for t in lines)
        bh = lh * len(lines) + 14
        bottom = 508
        x0 = (W - tw) / 2 - 22; x1 = (W + tw) / 2 + 22; y0 = bottom - bh
        _band(im, (x0, y0, x1, bottom), BROWN, 0.6, 12)
        dd = ImageDraw.Draw(im)
        for i, t in enumerate(lines):
            lw = dd.textlength(t, font=fs)
            dd.text(((W - lw) / 2, y0 + 7 + lh * i), t, font=fs, fill='white', stroke_width=2, stroke_fill=BROWN)
    else:
        _guide(d, (200, 450, 760, 513), '字幕')

    d = ImageDraw.Draw(im)
    if note:
        d.text((mx + 6, 360), note, font=f(16), fill=GRAY)
    # IPAGothic は '_'（アンダースコア）のグリフが空なので、線で描いて補う
    lab = f'{cut} / {start}\u2013{end}'
    fs = f(16); col = (90, 90, 90)
    tw = sum(d.textlength(c, font=fs) if c != '_' else 9 for c in lab)
    x = W - mx - tw - 6; ty = my + 8
    for c in lab:
        if c == '_':
            d.line([(x, ty + 17), (x + 8, ty + 17)], fill=col, width=1); x += 9
        else:
            d.text((x, ty), c, font=fs, fill=col); x += d.textlength(c, font=fs)
    im.convert('RGB').save(path)
