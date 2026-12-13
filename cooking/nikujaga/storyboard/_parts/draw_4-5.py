import sys, os
SB = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(SB, "_tools"))
from frame import Frame

# 主役エリア x240-720, y80-375 の内側に収める（絵は y380 より上）
def pot_top(f, cx, cy, r):
    d = f.draw
    d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=f.LINE, width=f.LINE_W)
    d.ellipse((cx-r+12, cy-r+12, cx+r-12, cy+r-12), outline=f.LINE, width=2)
    d.rectangle((cx-r-30, cy-6, cx-r, cy+6), outline=f.LINE, width=f.LINE_W)
    d.rectangle((cx+r, cy-6, cx+r+30, cy+6), outline=f.LINE, width=f.LINE_W)

def pot_45(f, cx, cy, r):
    d = f.draw
    d.ellipse((cx-r, cy-r*0.4, cx+r, cy+r*0.4), outline=f.LINE, width=f.LINE_W)
    d.line((cx-r, cy, cx-r+8, cy+r*0.6), fill=f.LINE, width=f.LINE_W)
    d.line((cx+r, cy, cx+r-8, cy+r*0.6), fill=f.LINE, width=f.LINE_W)
    d.arc((cx-r+8, cy+r*0.2, cx+r-8, cy+r*1.0), 0, 180, fill=f.LINE, width=f.LINE_W)

def potato(f, x, y, r=18):
    f.draw.ellipse((x-r, y-r*0.8, x+r, y+r*0.8), outline=f.LINE, width=f.LINE_W)

def arrows(f, x, y, n=3, size=22):
    for i in range(n):
        xx = x + i*size
        f.draw.polygon([(xx, y-size/2), (xx, y+size/2), (xx+size*0.8, y)], outline=f.LINE, width=2)

def flame(f, x, y, h=36):  # 小さな炎の形（C-FIRE）
    f.draw.polygon([(x, y-h/2), (x+h*0.3, y), (x+h*0.18, y+h/2), (x-h*0.18, y+h/2), (x-h*0.3, y)], outline=f.LINE)

def clock(f, x, y, r=28):
    d = f.draw
    d.ellipse((x-r, y-r, x+r, y+r), outline=f.LINE, width=f.LINE_W)
    d.line((x, y, x, y-r*0.7), fill=f.LINE, width=f.LINE_W)
    d.line((x, y, x+r*0.5, y+r*0.2), fill=f.LINE, width=f.LINE_W)

# cut_15 2:10-2:17 俯瞰
f = Frame("cut_15", "2:10", "2:17"); d = f.draw
pot_top(f, 400, 230, 120)
d.ellipse((400-95, 230-95, 400+95, 230+95), outline=f.LINE, width=2)  # 落としぶた
d.ellipse((400-8, 230-8, 400+8, 230+8), outline=f.LINE, width=2)
f.label(400, 190, "落としぶた→外す", 14)
for (x, y) in [(360, 280), (440, 285)]:
    potato(f, x, y)
d.line((640, 130, 580, 230), fill=f.LINE, width=f.LINE_W)  # 竹串
f.label(650, 118, "竹串", 14)
arrows(f, 650, 290); clock(f, 680, 335, 24)
f.label(675, 365, "早送り", 12)
f.num_box("15分後")
f.band("竹串がすっと＝中まで火が通った")
f.subtitle("15分後。竹串がすっと通れば\nOKです")
f.save(SB)

# cut_16 2:17-2:21 斜め45度
f = Frame("cut_16", "2:17", "2:21"); d = f.draw
pot_45(f, 400, 200, 150)
for (x, y) in [(350, 195), (420, 205), (470, 190)]:
    potato(f, x, y, 22)
f.label(400, 150, "ふたなし・煮汁が減る", 14)
d.line((650, 100, 520, 180), fill=f.LINE, width=f.LINE_W)  # おたま
d.arc((480, 165, 550, 215), 0, 180, fill=f.LINE, width=f.LINE_W)
f.label(650, 88, "おたまで回しかけ", 14)
f.num_box("中火で2分")
flame(f, 196, 60, 36)  # 数値枠の右隣に C-FIRE（中）
f.band("煮詰める＝ふたを取り汁を減らす")
f.subtitle("中火で2分煮詰め、")
f.save(SB)

# cut_17 2:21-2:25 俯瞰・火を止めたコンロ
f = Frame("cut_17", "2:21", "2:25"); d = f.draw
d.rounded_rectangle((250, 90, 700, 365), radius=14, outline=f.LINE, width=2)
pot_top(f, 400, 230, 100)
f.label(400, 230, "鍋（置いておく）", 14)
d.ellipse((560, 120, 650, 210), outline=f.LINE, width=2)  # 消えたバーナー
d.line((575, 135, 635, 195), fill=f.LINE, width=f.LINE_W); d.line((635, 135, 575, 195), fill=f.LINE, width=f.LINE_W)
f.label(605, 108, "火なし", 14)
d.ellipse((540, 255, 580, 295), outline=f.LINE, width=f.LINE_W)  # つまみ
d.line((560, 260, 560, 275), fill=f.LINE, width=f.LINE_W)
d.rectangle((590, 240, 650, 275), outline=f.LINE, width=f.LINE_W)  # つまみを回す手
f.label(620, 257, "手", 14)
f.label(560, 312, "つまみ OFF", 12)
arrows(f, 580, 330, 3, 18); clock(f, 670, 335, 20)
f.label(630, 362, "早送り", 12)
f.num_box("10分後")
# 数値枠の右隣に C-FIRE（止）＝火が消えた小アイコン（炎の輪郭＋×印）
from frame import _font
cx = 56 + 10 + d.textlength("10分後", font=_font(22)) + 10 + 22
flame(f, cx, 60, 36)
d.line((cx - 12, 48, cx + 12, 72), fill=f.LINE, width=3)
d.line((cx + 12, 48, cx - 12, 72), fill=f.LINE, width=3)
f.band("火を止めて10分おく", kind="kotsu")
f.subtitle("火を止めて10分おきます")
f.save(SB)
