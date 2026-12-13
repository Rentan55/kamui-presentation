import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard/_tools")
from frame import Frame, _font
SB = "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard"
BROWN = (0x4A, 0x2C, 0x1A)
HL = (0xFF, 0xF1, 0xC2)

def photo_frame(f, title):
    d = f.draw
    d.rectangle((48, 100, 520, 505), outline=f.LINE, width=2)
    f.label(284, 487, title, 14)

def card(f, rows_top, rows_bottom=None):
    d = f.draw
    x0, y0, x1, y1 = 545, 40, 912, 505
    d.rectangle((x0, y0, x1, y1), fill="white", outline=BROWN, width=4)
    fh, fb = _font(22), _font(20)
    y = y0 + 14
    d.text((x0 + 16, y), "材料（2人分）", font=fh, fill=BROWN)
    d.line((x0 + 16, y + 30, x1 - 16, y + 30), fill=BROWN, width=2)
    y += 42
    for n, q in rows_top:
        d.text((x0 + 22, y), n, font=fb, fill=BROWN)
        d.text((x1 - 22, y), q, font=fb, fill=BROWN, anchor="ra")
        y += 30
    if rows_bottom:
        y += 8
        d.rectangle((x0 + 8, y - 4, x1 - 8, y1 - 10), fill=HL, outline=BROWN, width=2)
        d.text((x0 + 16, y), "煮汁（2人分）", font=fh, fill=BROWN)
        d.line((x0 + 16, y + 30, x1 - 16, y + 30), fill=BROWN, width=2)
        y += 42
        for n, q in rows_bottom:
            d.text((x0 + 22, y), n, font=fb, fill=BROWN)
            d.text((x1 - 22, y), q, font=fb, fill=BROWN, anchor="ra")
            y += 30
    f.label((x0 + x1) // 2, y1 + 0, "", 12)

gu = [("牛こま切れ肉", "150g"), ("じゃがいも", "3個"), ("玉ねぎ", "1/2個"),
      ("にんじん", "1/2本"), ("しらたき", "100g"), ("サラダ油", "小さじ2")]
shiru = [("だし汁", "300ml"), ("酒", "大さじ2"), ("砂糖", "大さじ1"),
         ("みりん", "大さじ2"), ("しょうゆ", "大さじ2")]

# cut_03
f = Frame("cut_03", "0:10", "0:20")
photo_frame(f, "俯瞰（真上）具材 NJ-10")
d = f.draw; L = f.LINE; W = f.LINE_W
# 具材: 牛肉(皿)、じゃがいも3、玉ねぎ、にんじん、しらたき(ざる)
d.rectangle((70, 130, 230, 230), outline=L, width=W); f.label(150, 180, "牛肉150g")
for i, (cx, cy) in enumerate([(300, 180), (370, 160), (440, 195)]):
    d.ellipse((cx - 32, cy - 28, cx + 32, cy + 28), outline=L, width=W)
f.label(370, 225, "じゃがいも3個")
d.ellipse((80, 300, 190, 380), outline=L, width=W); d.arc((100, 310, 170, 370), 0, 360, fill=L)
f.label(135, 405, "玉ねぎ")
d.polygon([(250, 330), (400, 300), (405, 322), (255, 355)], outline=L, width=W)
f.label(330, 385, "にんじん")
d.ellipse((410, 330, 500, 420), outline=L, width=W)
for k in range(3): d.arc((425, 345 + k * 20, 485, 400 + k * 5), 0, 180, fill=L, width=2)
f.label(455, 440, "しらたき")
d.ellipse((60, 420, 130, 470), outline=L, width=2); f.label(95, 445, "油", 14)
card(f, gu)
f.num_box("材料（2人分）")
f.save(SB)

# cut_04
f = Frame("cut_04", "0:20", "0:30")
photo_frame(f, "俯瞰（真上）調味料 NJ-11")
d = f.draw
for (cx, cy, t) in [(130, 190, "だし汁\n300ml"), (285, 190, "酒"), (440, 190, "みりん"),
                    (205, 340, "しょうゆ"), (365, 340, "砂糖")]:
    d.ellipse((cx - 55, cy - 55, cx + 55, cy + 55), outline=L, width=W)
    d.ellipse((cx - 38, cy - 38, cx + 38, cy + 38), outline=L, width=2)
    f.label(cx, cy, t, 16)
card(f, gu, shiru)
f.num_box("煮汁（2人分）")
f.save(SB)
