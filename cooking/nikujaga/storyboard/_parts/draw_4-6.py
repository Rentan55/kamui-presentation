import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard/_tools")
from frame import Frame

SB = "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard"


def pot(f, cx, cy, rx=95, ry=34, h=55):
    """C-POT（斜め45度、奥に小さく配置）。主役エリア内。"""
    d, L, w = f.draw, f.LINE, f.LINE_W
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=L, width=w)
    d.arc((cx - rx, cy - ry + h, cx + rx, cy + ry + h), 0, 180, fill=L, width=w)
    d.line((cx - rx, cy, cx - rx, cy + h), fill=L, width=w)
    d.line((cx + rx, cy, cx + rx, cy + h), fill=L, width=w)
    d.rounded_rectangle((cx - rx - 45, cy + 8, cx - rx, cy + 22), radius=6, outline=L, width=w)  # 持ち手
    f.label(cx, cy + 20, "C-POT", 13)


def hand(f, x, y):
    """C-HAND（持ち手を握る手、ミトン付き）"""
    d, L, w = f.draw, f.LINE, f.LINE_W
    d.rounded_rectangle((x, y, x + 55, y + 38), radius=14, outline=L, width=w)
    d.ellipse((x + 38, y - 16, x + 66, y + 4), outline=L, width=w)
    f.label(x + 26, y + 52, "ミトン", 13)


def bowl(f, cx, cy, rx=210, ry=60):
    """C-PLATE（深皿）。横幅 rx*2 は本番 約900px 相当"""
    d, L, w = f.draw, f.LINE, f.LINE_W
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=L, width=w)
    d.arc((cx - rx, cy - ry + 40, cx + rx, cy + ry + 40), 0, 180, fill=L, width=w)
    d.line((cx - rx, cy, cx - rx, cy + 40), fill=L, width=w)
    d.line((cx + rx, cy, cx + rx, cy + 40), fill=L, width=w)
    f.label(cx + rx - 55, cy + 28, "C-PLATE", 12)


def food(f, cx, cy):
    """NJ-50: じゃがいもが下、牛肉・にんじん・しらたきが上"""
    d, L, w = f.draw, f.LINE, f.LINE_W
    for dx, dy in [(-90, 10), (-30, 16), (30, 12), (90, 8)]:
        d.ellipse((cx + dx - 30, cy + dy - 18, cx + dx + 30, cy + dy + 18), outline=L, width=w)
    f.label(cx, cy + 16, "じゃがいも", 13)
    for dx in (-70, -10):
        d.line([(cx + dx + i * 9, cy - 24 + (5 if i % 2 else -5)) for i in range(7)], fill=L, width=w)
    f.label(cx - 40, cy - 44, "牛肉", 13)
    for dx in (50, 80):
        d.polygon([(cx + dx, cy - 34), (cx + dx + 20, cy - 28), (cx + dx + 13, cy - 8), (cx + dx - 7, cy - 13)], outline=L, width=2)
    f.label(cx + 70, cy - 48, "にんじん", 13)
    d.arc((cx - 20, cy - 36, cx + 25, cy - 6), 200, 340, fill=L, width=2)
    d.arc((cx - 15, cy - 30, cx + 30, cy), 200, 340, fill=L, width=2)


# ---- cut_18 : 2:25-2:33 盛り付け（手前に深皿、奥に鍋を手で押さえる）
f = Frame("cut_18", "2:25", "2:33")
d, L, w = f.draw, f.LINE, f.LINE_W
pot(f, 330, 140)
hand(f, 175, 140)
f.label(330, 100, "熱い鍋はミトンの手で持ち手を押さえる", 13)
bowl(f, 540, 250)
food(f, 540, 242)
d.line((430, 175, 480, 215), fill=L, width=2)
d.polygon([(472, 205), (486, 220), (470, 220)], outline=L)
f.label(450, 205, "盛る", 13)
f.band("肉とにんじんは上に", "normal")
f.subtitle("じゃがいもを下に、\n肉とにんじんを上に盛ると")
f.save(SB)

# ---- cut_19 : 2:33-2:40 おたまで煮汁を少しかける
f = Frame("cut_19", "2:33", "2:40")
d, L, w = f.draw, f.LINE, f.LINE_W
bowl(f, 480, 255, rx=225, ry=62)
food(f, 480, 247)
d.ellipse((580, 110, 650, 150), outline=L, width=w)
d.line((640, 118, 740, 90), fill=L, width=w)
f.label(612, 130, "おたま", 13)
d.line((600, 150, 590, 235), fill=L, width=2)
d.line((615, 150, 607, 238), fill=L, width=2)
f.label(660, 200, "煮汁", 13)
for x in (390, 440, 490):  # C-STEAM
    d.arc((x, 130, x + 28, 190), 90, 270, fill=L, width=2)
f.label(440, 115, "C-STEAM", 12)
f.band("煮汁を少しかける", "normal")
f.subtitle("煮汁を少しかけたら完成です")
f.save(SB)
