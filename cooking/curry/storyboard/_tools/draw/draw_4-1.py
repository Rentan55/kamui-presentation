import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/_tools")
import rough as r
O="/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/"
G=r.GRAY
# cut_01
img,d=r.new()
d.ellipse((250,330,710,500),outline=G,width=3)
d.ellipse((290,345,670,485),outline=G,width=2)
d.arc((300,320,520,440),180,360,fill=G,width=2)
d.ellipse((330,360,500,440),outline=G,width=2)   # rice
d.polygon([(430,380),(640,375),(650,440),(560,470),(430,440)],outline=G,width=3) # curry
d.ellipse((520,395,560,420),outline=G,width=2); d.ellipse((590,405,625,428),outline=G,width=2)
r.text(d,(340,365),"ライス",16); r.text(d,(500,430),"カレー",16)
r.text(d,(730,420),"斜め45度",16)
r.title_center(d,"3分でわかる 基本のカレー",y=135)
r.finish(img,d,1,"0:00","0:04",O+"cut_01.png")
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
