import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard/_tools")
from frame import Frame

SB = "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard"


def pot(f, cx, cy, rx=130, ry=55):
    """斜め45度の鍋（楕円の口＋胴＋持ち手）"""
    d, L, w = f.draw, f.LINE, f.LINE_W
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=L, width=w)
    d.arc((cx - rx, cy - 5, cx + rx, cy + 2 * ry - 5 + 60), 0, 180, fill=L, width=w)
    d.line((cx - rx, cy, cx - rx, cy + 60), fill=L, width=w)
    d.line((cx + rx, cy, cx + rx, cy + 60), fill=L, width=w)
    d.rectangle((cx - rx - 55, cy + 5, cx - rx, cy + 22), outline=L, width=w)  # 持ち手
    f.label(cx, cy, "鍋（煮汁）")


def mitt(f, x, y):
    """ミトンをはめた手で鍋の持ち手を押さえる"""
    d, L, w = f.draw, f.LINE, f.LINE_W
    d.rounded_rectangle((x, y, x + 90, y + 55), radius=18, outline=L, width=w)
    d.ellipse((x + 62, y - 22, x + 98, y + 6), outline=L, width=w)  # 親指
    f.label(x + 45, y + 28, "ミトン", 14)


def bowl(f, cx, cy, rx=170, ry=62):
    d, L, w = f.draw, f.LINE, f.LINE_W
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=L, width=w)
    d.arc((cx - rx, cy - ry, cx + rx, cy + ry + 70), 0, 180, fill=L, width=w)
    d.line((cx - 50, cy + ry + 55, cx + 50, cy + ry + 55), fill=L, width=w)  # 高台
    f.label(cx + rx + 5, cy - ry - 12, "深めの器", 14)


def food(f, cx, cy):
    d, L, w = f.draw, f.LINE, f.LINE_W
    # 下: じゃがいも（ごろっと）
    for dx, dy in [(-70, 12), (-15, 22), (45, 14), (95, 8)]:
        d.ellipse((cx + dx - 32, cy + dy - 20, cx + dx + 32, cy + dy + 20), outline=L, width=w)
    f.label(cx - 15, cy + 22, "じゃがいも", 13)
    # 上: 牛肉（波線）
    for dx in (-50, 10):
        d.line([(cx + dx + i * 10, cy - 28 + (6 if i % 2 else -6)) for i in range(7)], fill=L, width=w)
    f.label(cx - 20, cy - 48, "牛肉", 13)
    # 上: にんじん（短冊/乱切り）
    for dx in (60, 90):
        d.polygon([(cx + dx, cy - 38), (cx + dx + 22, cy - 30), (cx + dx + 14, cy - 8), (cx + dx - 8, cy - 14)], outline=L, width=2)
    f.label(cx + 90, cy - 52, "にんじん", 13)
    # しらたき（細い曲線）
    d.arc((cx - 110, cy - 30, cx - 60, cy), 200, 340, fill=L, width=2)
    d.arc((cx - 105, cy - 22, cx - 55, cy + 8), 200, 340, fill=L, width=2)
    f.label(cx - 100, cy - 44, "しらたき", 13)


# ---- cut_18 : 2:25-2:33 斜め45度の手元寄り（左=鍋+ミトン、右=器）
f = Frame("cut_18", "2:25", "2:33")
pot(f, 230, 250)
mitt(f, 70, 255)
bowl(f, 680, 265)
food(f, 680, 252)
f.label(480, 120, "鍋は動かさずミトンで押さえる", 16)
f.draw.line((335, 250, 450, 250), fill=f.LINE, width=2)
f.draw.polygon([(450, 244), (462, 250), (450, 256)], outline=f.LINE)
f.label(400, 235, "盛る", 14)
f.band("肉とにんじんは上に", "normal")
f.save(SB)

# ---- cut_19 : 2:33-2:40 斜め45度の手元寄り、器に寄る（おたまで煮汁）
f = Frame("cut_19", "2:33", "2:40")
d, L, w = f.draw, f.LINE, f.LINE_W
bowl(f, 500, 330, rx=300, ry=105)
food(f, 500, 322)
# おたま（右上から）
d.ellipse((620, 120, 700, 170), outline=L, width=w)
d.line((690, 130, 850, 60), fill=L, width=w)
f.label(660, 145, "おたま", 14)
# 煮汁の流れ
d.line((640, 170, 620, 230), fill=L, width=2)
d.line((655, 170, 640, 235), fill=L, width=2)
f.label(700, 215, "煮汁", 14)
f.band("煮汁を少しかける", "normal")
f.save(SB)
