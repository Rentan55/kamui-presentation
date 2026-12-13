import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard/_tools")
from frame import Frame
SB = "/home/user/kamui-presentation/.worktrees/nikujaga/cooking/nikujaga/storyboard"

# cut_20: 斜め45度。C-STEAM＋C-PLATE（深皿）に NJ-60（割ったじゃがいも断面＋箸）
f = Frame("cut_20", "2:40", "2:44")
d, L, w = f.draw, f.LINE, f.LINE_W
d.ellipse((290, 230, 670, 340), outline=L, width=w)            # C-PLATE 深皿（縁）
d.arc((310, 255, 650, 345), 0, 180, fill=L, width=w)
d.ellipse((400, 170, 560, 270), outline=L, width=w)            # NJ-60 割ったじゃがいも
d.line((480, 172, 480, 268), fill=L, width=w)                  # 断面の割れ目
d.ellipse((425, 200, 455, 225), outline=L, width=2)
d.ellipse((505, 208, 535, 233), outline=L, width=2)
d.line((350, 100, 465, 225), fill=L, width=w)                  # NJ-60 箸（2本）
d.line((375, 92, 490, 218), fill=L, width=w)
for x in (430, 480, 530):                                       # C-STEAM 湯気3本
    d.arc((x - 14, 100, x + 6, 140), 270, 90, fill=L, width=2)
    d.arc((x - 6, 135, x + 14, 175), 90, 270, fill=L, width=2)
f.label(480, 320, "C-PLATE 深皿"); f.label(620, 190, "NJ-60 断面")
f.label(330, 95, "箸"); f.label(560, 120, "C-STEAM")
f.subtitle("ほくほく、味しみの肉じゃがです")
f.save(SB)

# cut_21: NJ-01 をぼかし背景に、コツ帯3本をテロップ段から上へ積む（上から1→2→3）
f = Frame("cut_21", "2:44", "2:52")
d = f.draw
G = (200, 200, 200)
d.ellipse((300, 100, 660, 280), outline=G, width=w)            # ぼかし背景（薄い線）
d.ellipse((340, 130, 620, 250), outline=G, width=2)
f.label(480, 90, "背景: 完成料理（ぼかし）NJ-01")
f.band("火を止めて10分おく", kind="kotsu")
f.band("落としぶたで弱火15分", kind="kotsu")
f.band("じゃがいもは先に炒める", kind="kotsu")
f.subtitle("コツは、先に炒める、")
f.save(SB)

# cut_22: C-ENDCARD ＋ NJ-61 料理名2行（1920x1080 で y560-740 = ラフ y280-370）
f = Frame("cut_22", "2:52", "3:00")
d = f.draw
d.rectangle((410, 90, 550, 160), outline=L, width=w)
f.label(480, 125, "C-LOGO 枠", size=18)
f.center_text("シリーズ：\n3分でわかる 基本の料理", y=212, size=24)
d.rectangle((330, 280, 630, 370), outline=L, width=2)           # 料理名の枠（y280-370）
f.center_text("基本のオムライス\n基本のカレー", y=325, size=28)
f.label(790, 325, "NJ-61 料理名", size=14)
f.subtitle("ほかの料理もぜひ見てくださいね")
f.save(SB)
