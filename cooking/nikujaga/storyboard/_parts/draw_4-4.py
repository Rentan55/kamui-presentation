import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard/_tools")
from frame import Frame
SB = "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard"

def pot_side(f, cx=480, cy=270, rw=230, rh=70):
    """斜め45度の鍋（楕円の口＋胴＋取っ手）"""
    d = f.draw
    d.ellipse((cx-rw, cy-rh, cx+rw, cy+rh), outline=f.LINE, width=f.LINE_W)
    d.line((cx-rw, cy, cx-rw+10, cy+120), fill=f.LINE, width=f.LINE_W)
    d.line((cx+rw, cy, cx+rw-10, cy+120), fill=f.LINE, width=f.LINE_W)
    d.arc((cx-rw+10, cy+50, cx+rw-10, cy+190), 0, 180, fill=f.LINE, width=f.LINE_W)
    d.rectangle((cx+rw, cy-8, cx+rw+110, cy+8), outline=f.LINE, width=f.LINE_W)
    f.label(cx, cy+150, "鍋")

def stove_flame(f, x, y):
    d = f.draw
    d.ellipse((x-40, y-10, x+40, y+10), outline=f.LINE, width=2)
    for dx in (-20, 0, 20):
        d.polygon([(x+dx-6, y), (x+dx, y-18), (x+dx+6, y)], outline=f.LINE)

def chopsticks(f, x, y):
    d = f.draw
    d.line((x, y, x+160, y-120), fill=f.LINE, width=f.LINE_W)
    d.line((x+16, y+6, x+176, y-114), fill=f.LINE, width=f.LINE_W)
    f.label(x+190, y-130, "菜箸")

def bits(f, pts, kind="rect", size=26):
    d = f.draw
    for (x, y) in pts:
        if kind == "rect":
            d.rectangle((x, y, x+size, y+size*0.7), outline=f.LINE, width=2)
        else:
            d.ellipse((x, y, x+size, y+size), outline=f.LINE, width=2)

def pot_top(f, cx=480, cy=270, r=190):
    d = f.draw
    d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=f.LINE, width=f.LINE_W)
    d.ellipse((cx-r+14, cy-r+14, cx+r-14, cy+r-14), outline=f.LINE, width=1)
    d.rectangle((cx+r, cy-10, cx+r+90, cy+10), outline=f.LINE, width=f.LINE_W)
    f.label(cx+r+45, cy+30, "取っ手")

# cut_08
f = Frame("cut_08", "1:00", "1:12")
pot_side(f)
bits(f, [(380, 255), (440, 275), (500, 250), (550, 280), (470, 235)])
f.label(480, 215, "牛肉（色が変わる）")
chopsticks(f, 560, 330)
stove_flame(f, 480, 470)
f.label(480, 498, "コンロ（中火）")
f.draw.text((150, 400), "ぱち", font=None, fill=f.LINE) if False else None
f.num_box("中火")
f.band("油はねに注意", kind="chui")
f.save(SB)

# cut_09
f = Frame("cut_09", "1:12", "1:25")
pot_side(f, rw=260, rh=80)
for (x, y, r) in [(370, 255, 34), (460, 275, 38), (550, 255, 34), (500, 235, 30)]:
    f.draw.ellipse((x-r, y-r*0.7, x+r, y+r*0.7), outline=f.LINE, width=2)
    f.draw.arc((x-r+8, y-r*0.5, x+r-14, y+r*0.1), 200, 320, fill=f.LINE, width=2)  # ツヤ
f.label(460, 225, "じゃがいも（表面のツヤ）")
bits(f, [(330, 280), (580, 285)], "rect", 22)
bits(f, [(420, 300)], "circle", 20)
f.label(330, 330, "玉ねぎ"); f.label(590, 330, "にんじん")
# ズームイン矢印
f.draw.rectangle((330, 190, 600, 320), outline=f.LINE, width=1)
f.draw.line((180, 130, 320, 190), fill=f.LINE, width=2)
f.label(150, 115, "ズームイン")
f.band("じゃがいもは先に炒める", kind="kotsu")
f.save(SB)

# cut_10
f = Frame("cut_10", "1:25", "1:32")
pot_top(f)
for (x, y) in [(400, 250), (470, 300), (530, 230), (560, 300), (430, 330)]:
    f.draw.ellipse((x-30, y-14, x+30, y+14), outline=f.LINE, width=2)
f.label(480, 270, "具材＋しらたき")
# だし注ぎ（計量カップ）
f.draw.rectangle((700, 110, 780, 190), outline=f.LINE, width=f.LINE_W)
f.draw.line((700, 120, 680, 112), fill=f.LINE, width=f.LINE_W)
for yy in (150, 170, 190):
    pass
f.draw.line((684, 118, 640, 190), fill=f.LINE, width=2)
f.label(740, 90, "だし汁")
f.num_box("だし300ml")
f.save(SB)

# cut_11
f = Frame("cut_11", "1:32", "1:40")
pot_top(f)
for (x, y) in [(400, 270), (520, 310), (450, 340), (540, 250)]:
    f.draw.ellipse((x-22, y-22, x+22, y+22), outline=f.LINE, width=1)
f.label(470, 290, "ふつふつ煮立つ")
# おたま
f.draw.ellipse((500, 210, 580, 260), outline=f.LINE, width=f.LINE_W)
f.draw.line((580, 225, 760, 140), fill=f.LINE, width=f.LINE_W)
f.label(690, 120, "おたま（アクをすくう）")
f.band("アクを取る", kind="normal")
f.save(SB)

# cut_12
f = Frame("cut_12", "1:40", "1:52")
pot_side(f, cy=250, rw=220, rh=65)
f.label(480, 255, "煮汁・具材")
# 計量スプーン寄り
f.draw.ellipse((640, 110, 740, 160), outline=f.LINE, width=f.LINE_W)
f.draw.line((740, 135, 880, 75), fill=f.LINE, width=f.LINE_W)
f.label(690, 90, "計量スプーン")
f.draw.line((660, 170, 600, 220), fill=f.LINE, width=2)
for i, t in enumerate(["酒", "砂糖", "みりん", "しょうゆ"]):
    x = 150 + i*110
    f.draw.rectangle((x, 420, x+80, 480), outline=f.LINE, width=2)
    f.label(x+40, 450, t)
f.label(330, 400, "順に加える（4点）")
f.num_box("酒・みりん・しょうゆ 大さじ2\n砂糖 大さじ1")
f.save(SB)

# cut_13
f = Frame("cut_13", "1:52", "2:00")
pot_side(f, cy=230, rw=220, rh=65)
f.draw.ellipse((300, 195, 660, 265), outline=f.LINE, width=2)
f.draw.ellipse((470, 222, 490, 238), outline=f.LINE, width=2)
f.label(480, 170, "落としぶた")
# コンロのつまみ
f.draw.ellipse((700, 380, 800, 480), outline=f.LINE, width=f.LINE_W)
f.draw.line((750, 430, 780, 395), fill=f.LINE, width=f.LINE_W)
f.draw.arc((680, 360, 820, 500), 200, 300, fill=f.LINE, width=2)
f.label(750, 505, "つまみを弱火へ")
# 手
f.draw.rounded_rectangle((820, 340, 900, 400), 20, outline=f.LINE, width=f.LINE_W)
f.label(860, 320, "手")
f.num_box("弱火で15分")
f.save(SB)

# cut_14
f = Frame("cut_14", "2:00", "2:10")
pot_top(f, cy=250, r=180)
f.draw.ellipse((330, 100, 630, 400), outline=f.LINE, width=2)
f.draw.ellipse((470, 245, 490, 255), outline=f.LINE, width=2)
f.label(480, 225, "落としぶた")
for (x, y) in [(310, 250), (650, 250), (480, 80), (480, 420), (360, 130), (600, 370)]:
    f.draw.ellipse((x-14, y-14, x+14, y+14), outline=f.LINE, width=1)
f.draw.arc((300, 70, 660, 430), 20, 100, fill=f.LINE, width=2)
f.draw.polygon([(350, 380), (330, 395), (360, 405)], outline=f.LINE)
f.label(480, 455, "ふちで煮汁がふつふつ回る")
f.num_box("弱火で15分")
f.band("落としぶたで弱火15分", kind="kotsu")
f.save(SB)
