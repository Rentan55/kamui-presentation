import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard/_tools")
from frame import Frame
SB = "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard"

# cut_01: 完成料理の斜め45度＋中央タイトル
f = Frame("cut_01", "0:00", "0:04")
d = f.draw
# 器（斜め45度：楕円の縁＋胴）
d.ellipse((280, 250, 680, 400), outline=f.LINE, width=f.LINE_W)
d.arc((280, 250, 680, 470), 0, 180, fill=f.LINE, width=f.LINE_W)
d.ellipse((330, 270, 630, 370), outline=f.LINE, width=2)
d.line((420, 468, 540, 468), fill=f.LINE, width=f.LINE_W)
# 具（じゃがいも・にんじん・肉の塊）
for (x, y, r) in [(420, 310, 28), (500, 300, 26), (560, 325, 24), (460, 340, 22)]:
    d.ellipse((x - r, y - r // 2 - 6, x + r, y + r // 2 + 6), outline=f.LINE, width=2)
# 湯気
for x in (400, 480, 560):
    pts = [(x + (12 if i % 2 else -12), 240 - i * 16) for i in range(5)]
    d.line(pts, fill=f.LINE, width=2)
f.label(480, 430, "完成の肉じゃが（器・斜め45度）")
f.center_text("3分でわかる\n基本の肉じゃが", y=150, size=44)
f.save(SB)

# cut_02: ズームアウト、器と鍋の引き
f = Frame("cut_02", "0:04", "0:10")
d = f.draw
# 器（小さめ・左）
d.ellipse((160, 330, 400, 410), outline=f.LINE, width=f.LINE_W)
d.arc((160, 330, 400, 460), 0, 180, fill=f.LINE, width=f.LINE_W)
d.ellipse((190, 342, 370, 398), outline=f.LINE, width=2)
f.label(280, 480, "器の肉じゃが")
# 鍋（右・両手鍋）
d.ellipse((470, 240, 790, 320), outline=f.LINE, width=f.LINE_W)
d.line((470, 280, 470, 420), fill=f.LINE, width=f.LINE_W)
d.line((790, 280, 790, 420), fill=f.LINE, width=f.LINE_W)
d.arc((470, 380, 790, 460), 0, 180, fill=f.LINE, width=f.LINE_W)
d.line((470, 300, 430, 300), fill=f.LINE, width=f.LINE_W)
d.line((790, 300, 830, 300), fill=f.LINE, width=f.LINE_W)
d.ellipse((520, 255, 740, 305), outline=f.LINE, width=2)
f.label(630, 480, "鍋ごと")
# ズームアウトの矢印
d.rectangle((120, 190, 840, 500), outline=(200, 200, 200), width=1)
d.line((860, 230, 900, 200), fill=f.LINE, width=2)
d.line((860, 230, 880, 232), fill=f.LINE, width=2)
d.line((860, 230, 862, 210), fill=f.LINE, width=2)
f.label(880, 255, "ZOOM OUT", size=14)
f.num_box("2人分\n約35分")
f.save(SB)
