import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard/_tools")
from frame import Frame
SB = "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard"

# cut_20: 斜め45度の手元寄り。箸でじゃがいもを割る断面と湯気
f = Frame("cut_20", "2:40", "2:44")
d, L, w = f.draw, f.LINE, f.LINE_W
d.ellipse((230, 330, 730, 470), outline=L, width=w)            # 器（縁）
d.arc((260, 360, 700, 480), 0, 180, fill=L, width=w)
d.ellipse((380, 290, 560, 400), outline=L, width=w)            # 割ったじゃがいも（上）
d.line((470, 292, 470, 398), fill=L, width=w)                  # 断面の割れ目
d.ellipse((410, 320, 450, 350), outline=L, width=2)
d.ellipse((490, 330, 530, 360), outline=L, width=2)
d.line((330, 150, 450, 310), fill=L, width=w)                  # 箸
d.line((350, 140, 475, 305), fill=L, width=w)
for x in (410, 470, 530):                                       # 湯気
    d.arc((x - 25, 190, x + 5, 250), 270, 90, fill=L, width=2)
    d.arc((x - 5, 230, x + 25, 290), 90, 270, fill=L, width=2)
f.label(480, 450, "器の肉じゃが"); f.label(600, 300, "割ったじゃがいも（断面・湯気）")
f.label(300, 130, "箸")
f.save(SB)

# cut_21: NJ-01をぼかし背景に、黄帯3本を上から1→2→3
f = Frame("cut_21", "2:44", "2:52")
d = f.draw
d.ellipse((300, 60, 660, 260), outline=(200, 200, 200), width=w)  # ぼかし背景（薄い線）
d.ellipse((340, 90, 620, 230), outline=(200, 200, 200), width=2)
f.label(480, 70, "背景: 完成料理（ぼかし）NJ-01")
f.band("火を止めて10分おく", kind="kotsu")
f.band("落としぶたで弱火15分", kind="kotsu")
f.band("じゃがいもは先に炒める", kind="kotsu")
f.save(SB)

# cut_22: C-ENDCARD
f = Frame("cut_22", "2:52", "3:00")
d = f.draw
d.rectangle((380, 60, 580, 170), outline=L, width=w)
f.label(480, 115, "C-LOGO 枠", size=20)
f.center_text("シリーズ：\n3分でわかる 基本の料理", y=225, size=30)
f.center_text("基本のオムライス", y=340, size=30)
f.center_text("基本のカレー", y=395, size=30)
f.label(480, 465, "C-ENDCARD（3本共通）", size=16)
f.save(SB)
