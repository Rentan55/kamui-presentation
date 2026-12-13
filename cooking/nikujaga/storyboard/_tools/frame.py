"""絵コンテ ラフ画の共通描画ヘルパー（映像組織 絵コンテ規約 v1 の 3. を実装）。

使い方（各区分のスクリプトから）:
    import sys; sys.path.insert(0, "<storyboard>/_tools")
    from frame import Frame
    f = Frame("cut_05", "0:30", "0:40")
    d = f.draw                     # PIL.ImageDraw。被写体はグレーの線で描く（f.LINE, f.LINE_W）
    d.ellipse((300, 200, 500, 380), outline=f.LINE, width=f.LINE_W)
    f.label(400, 290, "じゃがいも")  # 被写体の小ラベル（グレー）
    f.num_box("3分")                # 左上の数値テロップ枠（複数行は "\n" 区切り、複数回呼ぶと下に積む）
    f.band("じゃがいもは4等分", kind="normal")  # 下部中央の帯（normal/kotsu/chui）。複数回呼ぶと上に積む
    f.save("<storyboard>")          # <storyboard>/cut_05.png（960x540）
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 960, 540
FONT_PATHS = [
    "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
    "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf",
]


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
    NORMAL_BG = (200, 200, 200)  # 白文字が見えるよう、通常帯の下地は薄いグレーで示す

    def __init__(self, cut, start, end):
        self.cut, self.start, self.end = cut, start, end
        self.img = Image.new("RGB", (W, H), "white")
        self.draw = ImageDraw.Draw(self.img)
        self._num_y = int(H * 0.05) + 8
        self._band_bottom = int(H * 0.95) - 8
        self._safe_area()

    def _safe_area(self):
        x0, y0, x1, y1 = int(W * 0.05), int(H * 0.05), int(W * 0.95), int(H * 0.95)
        d = self.draw
        for x in range(x0, x1, 12):
            d.line((x, y0, min(x + 6, x1), y0), fill=(170, 170, 170))
            d.line((x, y1, min(x + 6, x1), y1), fill=(170, 170, 170))
        for y in range(y0, y1, 12):
            d.line((x0, y, x0, min(y + 6, y1)), fill=(170, 170, 170))
            d.line((x1, y, x1, min(y + 6, y1)), fill=(170, 170, 170))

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
        f = _font(size)
        tw = self.draw.textlength(text, font=f)
        bw = max(tw + 40, 300)
        bh = size + 18
        x0 = (W - bw) / 2
        y1 = self._band_bottom
        y0 = y1 - bh
        if kind == "kotsu":
            self.draw.rectangle((x0, y0, x0 + bw, y1), fill=self.KOTSU)
            self.draw.text((W / 2, (y0 + y1) / 2), text, font=f, fill="black", anchor="mm")
        elif kind == "chui":
            self.draw.rectangle((x0, y0, x0 + bw, y1), fill=self.CHUI)
            self.draw.text((W / 2, (y0 + y1) / 2), text, font=f, fill="white", anchor="mm")
        else:
            self.draw.rectangle((x0, y0, x0 + bw, y1), fill=self.NORMAL_BG)
            self.draw.text((W / 2, (y0 + y1) / 2), text, font=f, fill="white", anchor="mm",
                           stroke_width=2, stroke_fill=self.EDGE)
        self._band_bottom = y0 - 6

    def center_text(self, text, y=None, size=40):
        """タイトル・固定文言など中央に置く文字（白文字＋こげ茶縁）。"""
        y = H / 2 if y is None else y
        self.draw.multiline_text((W / 2, y), text, font=_font(size), fill="white", anchor="mm",
                                 align="center", stroke_width=3, stroke_fill=self.EDGE)

    def save(self, outdir):
        self.draw.text((W - 10, H - 8), f"{self.cut} / {self.start}–{self.end}", font=_font(14),
                       fill=(90, 90, 90), anchor="rb")
        path = f"{outdir}/{self.cut}.png"
        self.img.save(path)
        return path
