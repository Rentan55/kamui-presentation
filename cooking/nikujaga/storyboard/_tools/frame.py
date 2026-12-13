"""絵コンテ ラフ画の共通描画ヘルパー（映像組織 絵コンテ規約 v2）。

画面は 960x540（本番 1920x1080 の 1/2）。レイアウト（960x540 座標）:
    主役の絵 : x 240–720, y 80–375（本番 480–1440 / 160–750）。絵は y 380 より上に描く
    テロップ段: y 385–440（要点・コツ・注意の帯）
    字幕段   : y 450–513（最下段。2行のときは上へ伸ばす）
    数値枠   : 左上 x 48–328, y 27–97（num_box）
    セーフエリア: 外周5%（点線）。右下に cut 名と時間帯

使い方（各区分のスクリプトから）:
    import sys; sys.path.insert(0, "<storyboard>/_tools")
    from frame import Frame
    f = Frame("cut_05", "0:30", "0:40")   # ガイド線は自動で描かれる
    d = f.draw                     # PIL.ImageDraw。被写体はグレーの線で描く（f.LINE, f.LINE_W）
    d.ellipse((300, 120, 500, 330), outline=f.LINE, width=f.LINE_W)   # 主役エリア x240–720, y80–375 内
    f.label(400, 225, "じゃがいも")  # 被写体の小ラベル（グレー）
    f.num_box("3分")                # 左上の数値テロップ枠（複数行は "\\n" 区切り、複数回呼ぶと下に積む）
    f.band("じゃがいもは4等分", kind="normal")  # テロップ段の帯（normal/kotsu/chui）。複数回呼ぶと上に積む
    f.subtitle("まず、じゃがいもを\\n4等分に切ります")  # 字幕段（2行まで。空なら何も描かない）
    f.save("<storyboard>")          # <storyboard>/cut_05.png（960x540, RGB）
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 960, 540
FONT_PATHS = [
    "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
    "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf",
]

MAIN_AREA = (240, 80, 720, 375)
LIMIT_Y = 380
TELOP_SLOT = (385, 440)
SUB_SLOT = (450, 513)


def _font(size):
    for p in FONT_PATHS:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


class Frame:
    LINE = (128, 128, 128)
    LINE_W = 3
    KOTSU = (0xFF, 0xD5, 0x4A)
    CHUI = (0xD9, 0x53, 0x4F)
    EDGE = (0x4A, 0x2C, 0x1A)
    GUIDE_BLUE = (0x9C, 0xC9, 0xE8)
    GUIDE_RED = (240, 160, 160)
    GUIDE_GRAY = (200, 200, 200)

    def __init__(self, cut, start, end):
        self.cut, self.start, self.end = cut, start, end
        self.img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
        self.draw = ImageDraw.Draw(self.img)
        self._num_y = int(H * 0.05) + 8
        self._band_bottom = TELOP_SLOT[1] - 3
        self._safe_area()
        self.guides()

    # ---- 内部ヘルパー ----
    def _dotted_line(self, p0, p1, color, dash=6, gap=6):
        (x0, y0), (x1, y1) = p0, p1
        d = self.draw
        if y0 == y1:
            x = x0
            while x < x1:
                d.line((x, y0, min(x + dash, x1), y0), fill=color)
                x += dash + gap
        else:
            y = y0
            while y < y1:
                d.line((x0, y, x0, min(y + dash, y1)), fill=color)
                y += dash + gap

    def _dotted_rect(self, box, color, dash=6, gap=6):
        x0, y0, x1, y1 = box
        self._dotted_line((x0, y0), (x1, y0), color, dash, gap)
        self._dotted_line((x0, y1), (x1, y1), color, dash, gap)
        self._dotted_line((x0, y0), (x0, y1), color, dash, gap)
        self._dotted_line((x1, y0), (x1, y1), color, dash, gap)

    def _blend_rrect(self, box, radius, rgba):
        """半透明の角丸矩形を RGBA 合成する。"""
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle(box, radius=radius, fill=rgba)
        self.img.alpha_composite(ov)

    def _safe_area(self):
        x0, y0, x1, y1 = int(W * 0.05), int(H * 0.05), int(W * 0.95), int(H * 0.95)
        self._dotted_rect((x0, y0, x1, y1), (170, 170, 170), dash=6, gap=6)

    def guides(self):
        """配置ガイド（主役エリア・y380 の線・テロップ段・字幕段）。"""
        self._dotted_rect(MAIN_AREA, self.GUIDE_BLUE, dash=4, gap=4)
        self._dotted_line((int(W * 0.05), LIMIT_Y), (int(W * 0.95), LIMIT_Y), self.GUIDE_RED,
                          dash=4, gap=4)
        f = _font(10)
        self.draw.text((int(W * 0.95) - 2, LIMIT_Y - 2), "絵はこの線より上", font=f,
                       fill=self.GUIDE_RED, anchor="rb")
        for slot, name in ((TELOP_SLOT, "TELOP"), (SUB_SLOT, "字幕")):
            self._dotted_rect((150, slot[0], 810, slot[1]), self.GUIDE_GRAY, dash=3, gap=3)
            self.draw.text((54, (slot[0] + slot[1]) / 2), name, font=f, fill=(150, 150, 150),
                           anchor="lm")

    # ---- 公開 API ----
    def label(self, x, y, text, size=16):
        self.draw.text((x, y), text, font=_font(size), fill=self.LINE, anchor="mm")

    def num_box(self, text, size=22):
        f = _font(size)
        x = int(W * 0.05) + 8
        bbox = self.draw.multiline_textbbox((x + 10, self._num_y + 6), text, font=f)
        box = (x, self._num_y, bbox[2] + 10, bbox[3] + 8)
        self.draw.rectangle(box, outline=self.EDGE, width=2, fill="white")
        self.draw.multiline_text((x + 10, self._num_y + 6), text, font=f, fill=self.EDGE)
        self._num_y = box[3] + 6

    def band(self, text, kind="normal", size=26):
        """テロップ段（y385–440）の帯。複数回呼ぶと上へ積む。"""
        f = _font(size)
        tw = self.draw.textlength(text, font=f)
        bw = max(tw + 40, 300)
        bh = min(size + 18, TELOP_SLOT[1] - TELOP_SLOT[0] - 6)
        x0 = (W - bw) / 2
        y1 = self._band_bottom
        y0 = y1 - bh
        cy = (y0 + y1) / 2
        if kind == "kotsu":
            self.draw.rectangle((x0, y0, x0 + bw, y1), fill=self.KOTSU + (255,))
            fg = (0, 0, 0)
        elif kind == "chui":
            self.draw.rectangle((x0, y0, x0 + bw, y1), fill=self.CHUI + (255,))
            fg = (255, 255, 255)
        else:  # 白（不透明度90%）を白地で示すため、薄いグレーの枠線つき
            self.draw.rectangle((x0, y0, x0 + bw, y1), fill=(255, 255, 255, 255),
                                outline=(190, 190, 190), width=1)
            fg = self.EDGE
        self.draw.text((W / 2, cy), text, font=f, fill=fg + (255,), anchor="mm")
        self._band_bottom = y0 - 4

    def subtitle(self, text, size=22):
        """字幕段（y450–513）。#4A2C1A 60% の角丸帯＋白文字（縁取り付き）。2行まで。"""
        if not text or not text.strip():
            return
        lines = text.split("\n")[:2]
        f = _font(size)
        lh = size + 6
        tw = max(self.draw.textlength(ln, font=f) for ln in lines)
        bw = tw + 40
        bh = lh * len(lines) + 10
        y1 = SUB_SLOT[1]
        y0 = y1 - bh
        x0 = (W - bw) / 2
        self._blend_rrect((x0, y0, x0 + bw, y1), 10, self.EDGE + (153,))
        for i, ln in enumerate(lines):
            self.draw.text((W / 2, y0 + 5 + lh * i + lh / 2), ln, font=f, fill=(255, 255, 255, 255),
                           anchor="mm", stroke_width=1, stroke_fill=self.EDGE + (255,))

    def center_text(self, text, y=None, size=40):
        """タイトル・固定文言など中央に置く文字（白文字＋こげ茶縁）。"""
        y = H / 2 if y is None else y
        self.draw.multiline_text((W / 2, y), text, font=_font(size), fill="white", anchor="mm",
                                 align="center", stroke_width=3, stroke_fill=self.EDGE)

    def save(self, outdir):
        self.draw.text((W - 10, H - 8), f"{self.cut} / {self.start}–{self.end}", font=_font(14),
                       fill=(90, 90, 90), anchor="rb")
        path = f"{outdir}/{self.cut}.png"
        self.img.convert("RGB").save(path)
        return path
