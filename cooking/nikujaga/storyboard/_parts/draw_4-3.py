import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard/_tools")
from frame import Frame
SB = "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard"

def board(f, pts):
    f.draw.polygon(pts, outline=f.LINE, width=f.LINE_W)

def hand(f, x, y, curled=True):
    """猫の手: 指先を内側に曲げた手の簡略線画"""
    d = f.draw
    d.rounded_rectangle((x, y, x + 120, y + 70), 20, outline=f.LINE, width=f.LINE_W)
    for i in range(4):
        cx = x + 15 + i * 28
        d.ellipse((cx - 11, y - 22, cx + 11, y + 6), outline=f.LINE, width=f.LINE_W)
    f.label(x + 60, y + 35, "猫の手")

def knife(f, x, y):
    """柄が手側、刃先は手の反対側(右)。刃先は人に向けない"""
    d = f.draw
    d.rounded_rectangle((x, y - 18, x + 80, y + 16), 8, outline=f.LINE, width=f.LINE_W)
    d.polygon([(x + 80, y - 18), (x + 240, y - 10), (x + 250, y + 16), (x + 80, y + 16)], outline=f.LINE, width=f.LINE_W)
    f.label(x + 150, y - 40, "包丁（刃先は手の反対側）", 14)

# ---- cut_05 斜め45度の手元寄り
f = Frame("cut_05", "0:30", "0:40"); d = f.draw
board(f, [(150, 250), (700, 250), (760, 440), (100, 440)])
f.label(430, 425, "まな板")
d.ellipse((380, 300, 470, 365), outline=f.LINE, width=f.LINE_W); f.label(425, 332, "じゃがいも", 13)
d.ellipse((500, 320, 560, 365), outline=f.LINE, width=f.LINE_W)
d.ellipse((565, 330, 625, 375), outline=f.LINE, width=f.LINE_W); f.label(560, 395, "4等分したもの")
hand(f, 230, 330)
knife(f, 340, 285)
# 奥のボウル
d.ellipse((730, 130, 900, 190), outline=f.LINE, width=f.LINE_W)
d.arc((730, 150, 900, 250), 0, 180, fill=f.LINE, width=f.LINE_W)
d.line((745, 175, 885, 175), fill=f.LINE, width=2)
f.label(815, 270, "水を張ったボウル（奥）")
f.band("水にさらす", "normal"); f.band("じゃがいもは4等分", "normal")
f.save(SB)

# ---- cut_06 斜め45度 猫の手の寄り
f = Frame("cut_06", "0:40", "0:50"); d = f.draw
board(f, [(120, 230), (760, 230), (830, 470), (60, 470)])
# 玉ねぎ（くし形）
d.pieslice((120, 270, 260, 390), 200, 340, outline=f.LINE, width=f.LINE_W)
d.pieslice((140, 290, 280, 410), 200, 340, outline=f.LINE, width=f.LINE_W)
f.label(200, 430, "玉ねぎ（くし形）")
# にんじん乱切り
for (x, y) in [(560, 340), (620, 360), (680, 335)]:
    d.polygon([(x, y), (x + 50, y - 12), (x + 70, y + 22), (x + 15, y + 40)], outline=f.LINE, width=f.LINE_W)
f.label(620, 430, "にんじん（乱切り）")
# 猫の手 大きく寄り
x, y = 330, 300
d.rounded_rectangle((x, y + 40, x + 190, y + 130), 30, outline=f.LINE, width=f.LINE_W)
for i in range(4):
    cx = x + 25 + i * 42
    d.ellipse((cx - 17, y, cx + 17, y + 48), outline=f.LINE, width=f.LINE_W)
d.arc((x + 5, y - 8, x + 185, y + 40), 200, 340, fill=f.LINE, width=2)
f.label(x + 95, y + 85, "猫の手（指先は内側）", 16)
# 包丁: 刃先は手と反対側（右）、自分(手前)に向けない
d.rounded_rectangle((545, 255, 625, 290), 8, outline=f.LINE, width=f.LINE_W)
d.polygon([(625, 255), (790, 262), (800, 290), (625, 290)], outline=f.LINE, width=f.LINE_W)
f.label(700, 238, "包丁（刃先は手の反対側へ）", 14)
f.band("押さえる手は猫の手", "chui")
f.save(SB)

# ---- cut_07 俯瞰
f = Frame("cut_07", "0:50", "1:00"); d = f.draw
# 小鍋（左）
d.ellipse((90, 170, 330, 410), outline=f.LINE, width=f.LINE_W)
d.ellipse((115, 195, 305, 385), outline=f.LINE, width=2)
d.line((330, 290, 372, 284), fill=f.LINE, width=f.LINE_W)
for (x, y) in [(160, 260), (200, 300), (150, 330), (230, 250), (240, 340)]:
    d.arc((x, y, x + 60, y + 40), 20, 330, fill=f.LINE, width=2)
f.label(210, 292, "しらたき", 15); f.label(210, 428, "小鍋（湯・湯気に注意）", 15)
for x in (150, 210, 270):
    d.arc((x, 130, x + 30, 165), 90, 270, fill=(170, 170, 170), width=2)
# 矢印→
d.line((345, 300, 410, 300), fill=f.LINE, width=f.LINE_W); d.polygon([(410, 288), (430, 300), (410, 312)], outline=f.LINE)
# ざる（中央）
d.ellipse((440, 190, 620, 370), outline=f.LINE, width=f.LINE_W)
for k in range(5):
    d.line((470 + k * 30, 215, 470 + k * 30, 345), fill=(190, 190, 190), width=1)
f.label(530, 390, "ざる（上げる）", 15)
d.line((630, 300, 685, 300), fill=f.LINE, width=f.LINE_W); d.polygon([(685, 288), (705, 300), (685, 312)], outline=f.LINE)
# まな板＋キッチンばさみ（右）
d.rectangle((715, 200, 900, 370), outline=f.LINE, width=f.LINE_W); f.label(808, 385, "キッチンばさみで切る", 14)
d.ellipse((740, 270, 800, 300), outline=f.LINE, width=2); d.ellipse((740, 305, 800, 335), outline=f.LINE, width=2)
d.line((800, 285, 880, 235), fill=f.LINE, width=f.LINE_W); d.line((800, 320, 880, 250), fill=f.LINE, width=f.LINE_W)
f.num_box("3分")
f.band("しらたきは下ゆで", "normal")
f.save(SB)
