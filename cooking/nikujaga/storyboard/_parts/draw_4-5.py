import sys, os
SB = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(SB, "_tools"))
from frame import Frame

def pot(f, cx, cy, r, side=False):
    d = f.draw
    if not side:  # 俯瞰: 円2重＋持ち手
        d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=f.LINE, width=f.LINE_W)
        d.ellipse((cx-r+14, cy-r+14, cx+r-14, cy+r-14), outline=f.LINE, width=2)
        d.rectangle((cx-r-50, cy-8, cx-r, cy+8), outline=f.LINE, width=f.LINE_W)
        d.rectangle((cx+r, cy-8, cx+r+50, cy+8), outline=f.LINE, width=f.LINE_W)
    else:  # 斜め45度: 楕円の口＋胴
        d.ellipse((cx-r, cy-r*0.45, cx+r, cy+r*0.45), outline=f.LINE, width=f.LINE_W)
        d.line((cx-r, cy, cx-r+10, cy+r*0.8), fill=f.LINE, width=f.LINE_W)
        d.line((cx+r, cy, cx+r-10, cy+r*0.8), fill=f.LINE, width=f.LINE_W)
        d.arc((cx-r+10, cy+r*0.35, cx+r-10, cy+r*1.25), 0, 180, fill=f.LINE, width=f.LINE_W)

def potato(f, x, y, r=22):
    f.draw.ellipse((x-r, y-r*0.8, x+r, y+r*0.8), outline=f.LINE, width=f.LINE_W)

def arrows(f, x, y, n=3, size=28):  # 早送り「▶▶」
    for i in range(n):
        xx = x + i*size
        f.draw.polygon([(xx, y-size/2), (xx, y+size/2), (xx+size*0.8, y)], outline=f.LINE, width=2)

def clock(f, x, y, r=36):
    d = f.draw
    d.ellipse((x-r, y-r, x+r, y+r), outline=f.LINE, width=f.LINE_W)
    d.line((x, y, x, y-r*0.7), fill=f.LINE, width=f.LINE_W)
    d.line((x, y, x+r*0.5, y+r*0.2), fill=f.LINE, width=f.LINE_W)

# cut_15 2:10-2:17 俯瞰
f = Frame("cut_15", "2:10", "2:17"); d = f.draw
pot(f, 380, 290, 150)
d.ellipse((380-125, 290-125, 380+125, 290+125), outline=f.LINE, width=2)  # 落としぶた
d.ellipse((380-10, 290-10, 380+10, 290+10), outline=f.LINE, width=2)
f.label(380, 290+60, "落としぶた→取る")
for (x, y) in [(330, 330), (420, 340)]:
    potato(f, x, y)
f.label(380, 460, "鍋（俯瞰）")
# 竹串を刺す手元（右）
d.line((640, 200, 560, 330), fill=f.LINE, width=f.LINE_W)  # 竹串
d.ellipse((540, 320, 580, 350), outline=f.LINE, width=f.LINE_W)
f.label(680, 190, "竹串")
d.rectangle((650, 130, 740, 180), outline=f.LINE, width=f.LINE_W)
f.label(695, 155, "手")
arrows(f, 760, 300); clock(f, 800, 400)
f.label(800, 450, "早送り（約2倍速）")
f.num_box("15分後")
f.save(SB)

# cut_16 2:17-2:21 斜め45度の手元寄り
f = Frame("cut_16", "2:17", "2:21"); d = f.draw
pot(f, 400, 300, 190, side=True)
for (x, y) in [(340, 290), (430, 305), (500, 280)]:
    potato(f, x, y, 26)
f.label(400, 250, "ふたなし・煮汁が減る")
# おたま
d.line((620, 120, 520, 250), fill=f.LINE, width=f.LINE_W)
d.arc((470, 230, 540, 290), 0, 180, fill=f.LINE, width=f.LINE_W)
f.label(660, 110, "おたまで回しかけ")
# 炎（中火）
for x in (350, 400, 450):
    d.polygon([(x, 490), (x-10, 515), (x+10, 515)], outline=f.LINE)
f.label(400, 470, "中火")
f.num_box("中火で2分")
f.save(SB)

# cut_17 2:21-2:25 俯瞰・火が消えたコンロ
f = Frame("cut_17", "2:21", "2:25"); d = f.draw
d.rectangle((160, 90, 700, 470), outline=f.LINE, width=2)
f.label(430, 480, "コンロ（俯瞰）", 14)
pot(f, 330, 280, 120)
f.label(330, 280, "鍋（ふた無し・置いておく）")
# 消えた火のバーナー（点線の輪）
d.ellipse((530, 230, 640, 340), outline=f.LINE, width=2)
d.line((545, 245, 625, 325), fill=f.LINE, width=f.LINE_W); d.line((625, 245, 545, 325), fill=f.LINE, width=f.LINE_W)
f.label(585, 365, "火が消えた（×）")
# つまみ OFF
d.ellipse((620, 400, 660, 440), outline=f.LINE, width=f.LINE_W)
f.label(640, 460, "つまみ OFF", 14)
arrows(f, 740, 240); clock(f, 800, 330)
f.label(800, 385, "早送り")
f.num_box("10分後")
f.band("火を止めて10分おく", kind="kotsu")
f.save(SB)
