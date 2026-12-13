# cut_01 の正は cut_01_standalone.py（このファイルは cut_02 だけを描く）
import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/_tools")
import rough as r
O="/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/"
G=r.GRAY
# cut_02
img,d=r.new()
d.ellipse((230,170,730,500),outline=G,width=3)
d.ellipse((260,195,700,475),outline=G,width=2)
d.ellipse((290,220,670,450),outline=G,width=2)
r.text(d,(480,335),"鍋（俯瞰）",18,anchor="mm")
d.ellipse((600,380,690,430),outline=G,width=3)  # ladle bowl
d.line([(690,400),(840,260)],fill=G,width=3)
d.line([(600,400),(560,420)],fill=G,width=1)
r.text(d,(790,330),"お玉",16)
r.arrow(d,(760,470),(660,430))
r.text(d,(400,490),"俯瞰→お玉で寄り",16)
r.num_box(d,"2人分／約30分")
r.subtitle(d,'2人分を、約30分で作ります。'); r.finish(img,d,2,"0:04","0:10",O+"cut_02.png")
