import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard/_tools")
from frame import Frame
SB = "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard"

def board(f, box):
    f.draw.rounded_rectangle(box, 16, outline=f.LINE, width=f.LINE_W)

def cat_hand(f, x, y):
    """猫の手: 指先を内側に曲げた手の簡略線画（幅約120）"""
    d = f.draw
    d.rounded_rectangle((x, y + 20, x + 120, y + 80), 20, outline=f.LINE, width=f.LINE_W)
    for i in range(4):
        cx = x + 15 + i * 30
        d.ellipse((cx - 12, y - 4, cx + 12, y + 28), outline=f.LINE, width=f.LINE_W)
    f.label(x + 60, y + 52, "猫の手", 14)

def knife(f, x, y):
    """柄が手側(左)、刃先は手の反対側(右)。刃先は人に向けない"""
    d = f.draw
    d.rounded_rectangle((x, y - 12, x + 60, y + 10), 8, outline=f.LINE, width=f.LINE_W)
    d.polygon([(x + 60, y - 12), (x + 190, y - 6), (x + 196, y + 10), (x + 60, y + 10)],
              outline=f.LINE, width=f.LINE_W)
    f.label(x + 110, y - 26, "包丁（刃先は手の反対側）", 12)

# ---- cut_05 まな板（斜め45度）。用語テロップ込みで帯3本、絵は y 295 より上
f = Frame("cut_05", "0:30", "0:40"); d = f.draw
board(f, (250, 135, 710, 290)); f.label(480, 279, "まな板", 12)
cat_hand(f, 275, 185)
d.ellipse((415, 170, 495, 240), outline=f.LINE, width=f.LINE_W); f.label(455, 205, "皮をむいた", 11)
for i in range(4):
    x = 515 + (i % 2) * 52; y = 160 + (i // 2) * 42
    d.ellipse((x, y, x + 50, y + 44), outline=f.LINE, width=2)
f.label(567, 255, "4等分", 12)
knife(f, 405, 148)
d.ellipse((265, 82, 385, 104), outline=f.LINE, width=f.LINE_W)
d.arc((265, 92, 385, 122), 0, 180, fill=f.LINE, width=f.LINE_W)
f.label(325, 128, "水を張ったボウル", 11)
f.band("じゃがいもは4等分"); f.band("水にさらす")
f.band("水にさらす＝切って水につける", size=22)
f.subtitle("じゃがいもは皮をむいて4等分に\nし、水にさらします")
f.save(SB)

# ---- cut_06 猫の手（斜め45度）。帯3本（くし形・乱切りは順に出す用語テロップを重ねて表示）
f = Frame("cut_06", "0:40", "0:50"); d = f.draw
board(f, (250, 100, 710, 290)); f.label(480, 279, "まな板", 12)
d.pieslice((275, 150, 355, 220), 200, 340, outline=f.LINE, width=f.LINE_W)
d.pieslice((295, 165, 375, 235), 200, 340, outline=f.LINE, width=f.LINE_W)
f.label(325, 258, "玉ねぎ（くし形）", 12)
for (x, y) in [(580, 175), (625, 190), (665, 170)]:
    d.polygon([(x, y), (x + 32, y - 8), (x + 44, y + 14), (x + 8, y + 26)], outline=f.LINE, width=f.LINE_W)
f.label(625, 258, "にんじん（乱切り）", 12)
x, y = 400, 140
d.rounded_rectangle((x, y + 35, x + 150, y + 105), 24, outline=f.LINE, width=f.LINE_W)
for i in range(4):
    cx = x + 20 + i * 37
    d.ellipse((cx - 15, y, cx + 15, y + 42), outline=f.LINE, width=f.LINE_W)
f.label(x + 75, y + 70, "猫の手（指先は内側）", 13)
knife(f, 500, 118)
f.band("押さえる手は猫の手", "chui")
f.band("くし形＝放射状に切る", size=22)
f.band("乱切り＝回しながら斜めに切る", size=22)
f.subtitle("玉ねぎはくし形、\nにんじんは乱切り")
f.save(SB)

# ---- cut_07 俯瞰
f = Frame("cut_07", "0:50", "1:00"); d = f.draw
d.ellipse((260, 160, 420, 320), outline=f.LINE, width=f.LINE_W)
d.ellipse((277, 177, 403, 303), outline=f.LINE, width=2)
d.line((420, 240, 450, 236), fill=f.LINE, width=f.LINE_W)
for (x, y) in [(295, 215), (330, 245), (300, 262), (350, 205)]:
    d.arc((x, y, x + 45, y + 30), 20, 330, fill=f.LINE, width=2)
f.label(340, 330, "小鍋でゆでる（湯気に注意）", 12)
for x in (300, 335, 370):
    d.arc((x, 110, x + 22, 145), 90, 270, fill=(170, 170, 170), width=2)
d.line((435, 240, 465, 240), fill=f.LINE, width=2); d.polygon([(465, 232), (480, 240), (465, 248)], outline=f.LINE)
d.ellipse((485, 175, 585, 275), outline=f.LINE, width=f.LINE_W)
for k in range(4):
    d.line((505 + k * 24, 195, 505 + k * 24, 255), fill=(190, 190, 190), width=1)
f.label(535, 295, "ざる", 12)
d.line((590, 240, 615, 240), fill=f.LINE, width=2); d.polygon([(615, 232), (630, 240), (615, 248)], outline=f.LINE)
board(f, (635, 185, 720, 285)); f.label(678, 300, "ばさみで切る", 11)
d.ellipse((648, 215, 668, 232), outline=f.LINE, width=2); d.ellipse((648, 238, 668, 255), outline=f.LINE, width=2)
d.line((668, 224, 708, 205), fill=f.LINE, width=f.LINE_W); d.line((668, 247, 708, 215), fill=f.LINE, width=f.LINE_W)
f.num_box("3分")
f.band("しらたきは下ゆで")
f.band("沸騰＝大きな泡がぼこぼこ", size=22)
f.subtitle("しらたきは3分ゆでて\n臭みを抜き、食べやすく切ります")
f.save(SB)
