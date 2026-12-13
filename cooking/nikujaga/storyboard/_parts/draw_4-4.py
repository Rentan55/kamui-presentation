import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard/_tools")
from frame import Frame, _font
SB = "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard"
# 被写体はグレー線。主役エリア x240-720 / y80-375 内。帯を積むカットは絵を y 330 より上に収める。

def pot_side(f, cx=480, cy=140, rw=170, rh=42, bh=95):
    d = f.draw
    d.line((cx-rw, cy, cx-rw+10, cy+bh), fill=f.LINE, width=f.LINE_W)
    d.line((cx+rw, cy, cx+rw-10, cy+bh), fill=f.LINE, width=f.LINE_W)
    d.arc((cx-rw+10, cy+bh-rh, cx+rw-10, cy+bh+rh), 0, 180, fill=f.LINE, width=f.LINE_W)
    d.ellipse((cx-rw, cy-rh, cx+rw, cy+rh), outline=f.LINE, width=f.LINE_W)
    d.rectangle((cx+rw, cy-6, cx+rw+45, cy+6), outline=f.LINE, width=f.LINE_W)
    return cy+bh+rh

def stove(f, cx=480, y=292):
    d = f.draw
    d.rounded_rectangle((cx-190, y, cx+190, y+28), 8, outline=f.LINE, width=f.LINE_W)
    for dx in (-30, 0, 30):
        d.polygon([(cx+dx-8, y), (cx+dx, y-20), (cx+dx+8, y)], outline=f.LINE)

def pot_top(f, cx=480, cy=215, r=125):
    d = f.draw
    d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=f.LINE, width=f.LINE_W)
    d.ellipse((cx-r+12, cy-r+12, cx+r-12, cy+r-12), outline=f.LINE, width=1)
    d.rectangle((cx+r, cy-8, cx+r+60, cy+8), outline=f.LINE, width=f.LINE_W)

def chopsticks(f, x, y):
    d = f.draw
    d.line((x, y, x+150, y-85), fill=f.LINE, width=f.LINE_W)
    d.line((x+14, y+8, x+164, y-77), fill=f.LINE, width=f.LINE_W)
    f.label(x+150, y-100, "菜箸（手が持つ）", 14)

def bits(f, pts, kind="rect", size=26):
    d = f.draw
    for (x, y) in pts:
        if kind == "rect":
            d.rectangle((x, y, x+size, y+size*0.7), outline=f.LINE, width=2)
        else:
            d.ellipse((x, y, x+size, y+size), outline=f.LINE, width=2)

def flame(d, x, y, s, col):
    d.polygon([(x-s*0.5, y), (x, y-s*1.4), (x+s*0.5, y)], outline=col, width=2)

def num_fire(f, text, level):
    """左上の数値枠＋右隣に C-FIRE の炎アイコン（弱=1・中=2・強=3 個）"""
    y0 = f._num_y
    tw = f.draw.textlength(text.split("\n")[0], font=_font(22))
    right = 56 + 10 + tw + 10
    f.num_box(text)
    cx, base = right + 22, y0 + 34
    for i in range(level):
        flame(f.draw, cx + i*20, base, 13, f.LINE)

# cut_08  油を入れてから点火→肉を炒める（斜め45度）
f = Frame("cut_08", "1:00", "1:12")
pot_side(f)
d = f.draw
d.rounded_rectangle((262, 95, 300, 150), 6, outline=f.LINE, width=2)   # 油ボトル
d.line((300, 110, 350, 130), fill=f.LINE, width=2)                    # 鍋へ注ぐ
d.ellipse((345, 125, 355, 140), outline=f.LINE, width=2)
f.label(281, 83, "①油を入れる", 12)
bits(f, [(410, 140), (455, 155), (500, 137), (545, 153)])
f.label(480, 185, "②牛肉（色が変わる）", 14)
chopsticks(f, 560, 140)
stove(f)
f.label(480, 340, "③火をつける（炎はコンロ内のみ）", 12)
d.polygon([(650, 235), (670, 200), (690, 235)], outline=f.LINE, width=2)
f.label(670, 248, "油はね", 12)
num_fire(f, "中火", 2)
f.band("中火＝炎の先が鍋底に届く", kind="normal", size=20)
f.band("油はねに注意", kind="chui", size=20)
f.subtitle("鍋にサラダ油を中火で熱し、\n牛肉を色が変わるまで炒めます")
f.save(SB)

# cut_09  水気を切ってから入れる→炒める
f = Frame("cut_09", "1:12", "1:25")
pot_side(f)
d = f.draw
for (x, y, r) in [(420, 143, 32), (480, 155, 34), (545, 143, 30)]:
    d.ellipse((x-r, y-r*0.7, x+r, y+r*0.7), outline=f.LINE, width=2)
    d.arc((x-r+8, y-r*0.5, x+r-14, y+r*0.1), 200, 320, fill=f.LINE, width=2)
f.label(480, 195, "じゃがいも（表面のツヤ）", 14)
bits(f, [(385, 130)], "rect", 22); bits(f, [(580, 130)], "circle", 18)
chopsticks(f, 560, 140)
stove(f)
# ざる（水気を切る）
d.arc((245, 175, 305, 225), 0, 180, fill=f.LINE, width=f.LINE_W)
d.line((245, 200, 305, 200), fill=f.LINE, width=f.LINE_W)
for xx in (260, 275, 290):
    d.line((xx, 205, xx, 215), fill=f.LINE, width=1)
d.line((305, 190, 380, 160), fill=f.LINE, width=2)
f.label(275, 240, "ざるで水気を切る", 12)
d.rectangle((420, 115, 545, 180), outline=f.LINE, width=1)
f.label(480, 340, "ツヤへズームイン", 12)
f.band("水気を切ってから入れる", kind="normal", size=20)
f.band("じゃがいもは先に炒める", kind="kotsu", size=20)
f.subtitle("野菜を加えて炒めます")
f.save(SB)

# cut_10  しらたき＋だし（俯瞰）
f = Frame("cut_10", "1:25", "1:32")
pot_top(f, cx=470, cy=230, r=130)
for (x, y) in [(410, 200), (470, 250), (520, 195), (535, 260), (425, 275)]:
    f.draw.ellipse((x-26, y-12, x+26, y+12), outline=f.LINE, width=2)
for k in range(5):
    f.draw.arc((430+k*8, 110, 500+k*8, 170), 200, 340, fill=f.LINE, width=2)
f.label(470, 225, "具材＋しらたき", 14)
f.draw.rectangle((620, 100, 690, 160), outline=f.LINE, width=f.LINE_W)
f.draw.line((620, 108, 595, 100), fill=f.LINE, width=f.LINE_W)
f.draw.line((600, 105, 560, 160), fill=f.LINE, width=2)
f.label(655, 85, "だしのカップ", 14)
f.num_box("だし300ml")
f.subtitle("しらたきとだしを加え、")
f.save(SB)

# cut_11  アク取り（俯瞰）
f = Frame("cut_11", "1:32", "1:40")
pot_top(f, cx=470, cy=210, r=120)
for (x, y) in [(410, 230), (500, 265), (445, 280), (520, 195)]:
    f.draw.ellipse((x-20, y-20, x+20, y+20), outline=f.LINE, width=1)
f.label(470, 235, "煮立つ（アクの泡）", 14)
f.draw.ellipse((510, 160, 575, 195), outline=f.LINE, width=f.LINE_W)
f.draw.line((575, 175, 700, 110), fill=f.LINE, width=f.LINE_W)
f.label(660, 95, "おたま", 14)
f.draw.ellipse((330, 100, 400, 130), outline=f.LINE, width=2)
f.label(365, 88, "小皿", 12)
f.band("アク＝浮いてくる灰色の泡", kind="normal", size=20)
f.band("アクを取る", kind="normal", size=20)
f.subtitle("煮立ったらアクを取ります")
f.save(SB)

# cut_12  調味料（斜め45度）
f = Frame("cut_12", "1:40", "1:52")
pot_side(f, cx=450, cy=140, rw=150, rh=38, bh=70)
f.label(450, 150, "鍋", 14)
f.draw.ellipse((600, 95, 660, 125), outline=f.LINE, width=f.LINE_W)
f.draw.line((660, 110, 715, 85), fill=f.LINE, width=f.LINE_W)
f.draw.line((610, 125, 560, 150), fill=f.LINE, width=2)
f.label(660, 80, "計量スプーン", 12)
for i in range(4):
    x = 280 + i*100
    f.draw.rounded_rectangle((x, 290, x+70, 360), 8, outline=f.LINE, width=2)
    f.draw.rectangle((x+24, 275, x+46, 290), outline=f.LINE, width=2)
    f.label(x+35, 325, "調味料%d" % (i+1), 11)
f.label(480, 265, "4つを順に加える", 14)
f.num_box("酒・みりん・しょうゆ 大さじ2\n砂糖 大さじ1")
f.subtitle("酒、砂糖、みりん、\nしょうゆを加えます")
f.save(SB)

# cut_13  落としぶた＋弱火
f = Frame("cut_13", "1:52", "2:00")
pot_side(f, cx=420, cy=135, rw=150, rh=38, bh=75)
d = f.draw
d.ellipse((280, 105, 560, 165), outline=f.LINE, width=2)
d.ellipse((410, 125, 430, 145), outline=f.LINE, width=2)
f.label(420, 90, "落としぶた（具に直接のせる）", 12)
d.ellipse((590, 235, 660, 305), outline=f.LINE, width=f.LINE_W)
d.line((625, 270, 645, 242), fill=f.LINE, width=f.LINE_W)
d.arc((575, 220, 675, 320), 200, 300, fill=f.LINE, width=2)
d.rounded_rectangle((675, 245, 725, 295), 14, outline=f.LINE, width=f.LINE_W)
f.label(700, 230, "手", 12)
f.label(625, 330, "つまみを弱火へ", 12)
stove(f, cx=420, y=262)
num_fire(f, "弱火で15分", 1)
f.band("アルミホイルでもOK", kind="normal", size=20)
f.band("落としぶた＝具に直接のせるふた", kind="normal", size=20)
f.subtitle("落としぶたをして、弱火で15分")
f.save(SB)

# cut_14  落としぶたの周りで煮汁が回る（俯瞰）
f = Frame("cut_14", "2:00", "2:10")
pot_top(f, cx=470, cy=225, r=135)
f.draw.ellipse((370, 125, 570, 325), outline=f.LINE, width=2)
f.draw.ellipse((460, 220, 480, 230), outline=f.LINE, width=2)
f.label(470, 200, "落としぶた", 14)
for (x, y) in [(355, 225), (585, 225), (470, 110), (470, 340), (385, 135), (555, 315)]:
    f.draw.ellipse((x-10, y-10, x+10, y+10), outline=f.LINE, width=1)
f.draw.arc((345, 100, 595, 350), 20, 100, fill=f.LINE, width=2)
f.draw.polygon([(375, 335), (360, 350), (390, 355)], outline=f.LINE)
f.label(470, 365, "ふちで煮汁がふつふつ回る", 12)
num_fire(f, "弱火で15分", 1)
f.band("落としぶたで弱火15分", kind="kotsu")
f.subtitle("少ない煮汁が全体に回り、\n味がむらなくしみ込みます")
f.save(SB)
