import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard/_tools")
from frame import Frame, _font
SB = "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard"
BROWN = (0x4A, 0x2C, 0x1A)
HL = (0xFF, 0xF1, 0xC2)

# 材料カード（図版）。主役エリア右側、y372 より上に収める
CX0, CY0, CX1, CY1 = 640, 46, 912, 372

def card(f, rows_top, rows_bottom=None):
    d = f.draw
    d.rectangle((CX0, CY0, CX1, CY1), fill="white", outline=BROWN, width=4)
    fh, fb = _font(18), _font(16)
    y = CY0 + 6
    d.text((CX0 + 16, y), "材料（2人分）", font=fh, fill=BROWN)
    d.line((CX0 + 16, y + 26, CX1 - 16, y + 26), fill=BROWN, width=2)
    y += 31
    for n, q in rows_top:
        d.text((CX0 + 22, y), n, font=fb, fill=BROWN)
        d.text((CX1 - 22, y), q, font=fb, fill=BROWN, anchor="ra")
        y += 20
    if rows_bottom:
        y += 4
        d.rectangle((CX0 + 8, y - 2, CX1 - 8, CY1 - 8), fill=HL, outline=BROWN, width=2)
        d.text((CX0 + 16, y + 2), "煮汁（2人分）", font=fh, fill=BROWN)
        d.line((CX0 + 16, y + 28, CX1 - 16, y + 28), fill=BROWN, width=2)
        y += 32
        for n, q in rows_bottom:
            d.text((CX0 + 22, y), n, font=fb, fill=BROWN)
            d.text((CX1 - 22, y), q, font=fb, fill=BROWN, anchor="ra")
            y += 20

gu = [("牛こま切れ肉", "150g"), ("じゃがいも", "3個"), ("玉ねぎ", "1/2個"),
      ("にんじん", "1/2本"), ("しらたき", "100g"), ("サラダ油", "小さじ2")]
shiru = [("だし汁", "300ml"), ("酒", "大さじ2"), ("砂糖", "大さじ1"),
         ("みりん", "大さじ2"), ("しょうゆ", "大さじ2")]

# ---- cut_03 ----
f = Frame("cut_03", "0:10", "0:20")
d = f.draw; L = f.LINE; W = f.LINE_W
d.rounded_rectangle((240, 90, 525, 368), radius=14, outline=L, width=2)  # C-BG-BOARD
f.label(382, 102, "C-BG-BOARD", 11)
d.ellipse((256, 120, 346, 190), outline=L, width=W); f.label(301, 155, "牛肉", 15)
for cx, cy in [(390, 150), (450, 135), (480, 190)]:
    d.ellipse((cx - 30, cy - 25, cx + 30, cy + 25), outline=L, width=W)
f.label(420, 228, "じゃがいも×3", 13)
d.ellipse((260, 235, 340, 305), outline=L, width=W); d.arc((278, 247, 322, 293), 0, 360, fill=L)
f.label(300, 322, "玉ねぎ", 14)
d.rounded_rectangle((365, 255, 495, 280), radius=12, outline=L, width=W)
f.label(430, 298, "にんじん", 14)
d.ellipse((365, 318, 425, 360), outline=L, width=W)
for k in range(3): d.arc((373, 324 + k * 8, 417, 352), 0, 180, fill=L, width=2)
f.label(395, 348, "", 12)
d.rounded_rectangle((470, 310, 505, 360), radius=8, outline=L, width=W); f.label(487, 335, "油", 13)
card(f, gu)
f.num_box("材料（2人分）")
f.subtitle("材料は2人分。牛肉150g、\nじゃがいも3個、")
f.save(SB)

# ---- cut_04 ----
f = Frame("cut_04", "0:20", "0:30")
d = f.draw
d.rounded_rectangle((240, 90, 525, 350), radius=14, outline=L, width=2)  # C-BG-BOARD
f.label(382, 102, "C-BG-BOARD", 11)
for (cx, cy, t) in [(305, 160, "だし"), (382, 160, "酒"), (460, 160, "みりん"),
                    (340, 280, "しょうゆ"), (425, 280, "砂糖")]:
    d.ellipse((cx - 33, cy - 33, cx + 33, cy + 33), outline=L, width=W)
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), outline=L, width=2)
    f.label(cx, cy, t, 13)
card(f, gu, shiru)
f.num_box("煮汁（2人分）")
f.band("小さじ1＝5ml", kind="normal", size=18)
f.band("大さじ1＝15ml", kind="normal", size=18)
f.subtitle("煮汁はだし300ml、\n酒・みりん・しょうゆ各")
f.save(SB)
