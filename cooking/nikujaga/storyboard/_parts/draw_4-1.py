import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard/_tools")
from frame import Frame
SB = "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard"

def bowl(d, f, x0, x1, ytop, h):
    """深皿（斜め45度）：楕円の縁＋胴＋高台"""
    d.ellipse((x0, ytop, x1, ytop + h), outline=f.LINE, width=f.LINE_W)
    d.arc((x0, ytop + h * 0.0, x1, ytop + h * 2.0), 0, 180, fill=f.LINE, width=f.LINE_W)
    cx = (x0 + x1) / 2
    d.line((cx - (x1 - x0) * 0.15, ytop + h * 1.5 + 4, cx + (x1 - x0) * 0.15, ytop + h * 1.5 + 4),
           fill=f.LINE, width=f.LINE_W)
    # 具
    w = x1 - x0
    for (dx, dy, r) in [(-0.25, 0.45, 24), (0.0, 0.35, 22), (0.25, 0.5, 22), (-0.05, 0.62, 20), (0.15, 0.3, 16)]:
        x, y = cx + dx * w, ytop + dy * h
        d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), outline=f.LINE, width=2)

# cut_01: NJ-01 深皿の肉じゃが＋C-STEAM、タイトル（主役エリア上寄り）。字幕なし
f = Frame("cut_01", "0:00", "0:04")
d = f.draw
bowl(d, f, 255, 705, 225, 60)
for x in (400, 480, 560):  # C-STEAM
    pts = [(x + (12 if i % 2 else -12), 212 - i * 13) for i in range(5)]
    d.line(pts, fill=f.LINE, width=2)
f.label(480, 362, "NJ-01 肉じゃが（深皿）", size=14)
f.center_text("3分でわかる 基本の肉じゃが", y=110, size=34)
f.save(SB)

# cut_02: NJ-02 器（NJ-01）と C-POT を並べた引き
f = Frame("cut_02", "0:04", "0:10")
d = f.draw
bowl(d, f, 250, 450, 250, 45)
f.label(350, 362, "NJ-01 深皿", size=14)
for x in (320, 350, 380):
    d.line([(x + (8 if i % 2 else -8), 240 - i * 12) for i in range(4)], fill=f.LINE, width=2)
# C-POT（45度・両手鍋）
d.ellipse((490, 200, 710, 250), outline=f.LINE, width=f.LINE_W)
d.line((490, 225, 490, 320), fill=f.LINE, width=f.LINE_W)
d.line((710, 225, 710, 320), fill=f.LINE, width=f.LINE_W)
d.arc((490, 295, 710, 345), 0, 180, fill=f.LINE, width=f.LINE_W)
d.line((490, 240, 462, 240), fill=f.LINE, width=f.LINE_W)
d.line((710, 240, 738, 240), fill=f.LINE, width=f.LINE_W)
d.ellipse((510, 208, 690, 243), outline=f.LINE, width=2)
f.label(600, 362, "C-POT 鍋", size=14)
f.num_box("2人分／約35分")
f.subtitle("2人分を、約35分で作ります")
f.save(SB)
