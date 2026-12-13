import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/_tools")
import rough as r
O="/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/"
def bowl(d,col,w=3):
    d.ellipse((290,250,670,330),outline=col,width=w)
    d.arc((290,200,670,440),0,180,fill=col,width=w)
    d.ellipse((330,262,630,318),outline=col,width=w)
    d.line([(400,440),(560,440)],fill=col,width=w)
# cut_26
img,d=r.new(); bowl(d,r.GRAY)
for x in (400,480,560):
    d.arc((x-20,130,x+20,180),270,90,fill=r.GRAY,width=2); d.arc((x-20,175,x+20,225),90,270,fill=r.GRAY,width=2)
d.line([(700,300),(780,420)],fill=r.GRAY,width=4); d.ellipse((660,255,710,305),outline=r.GRAY,width=3)
r.text(d,(480,470),"カレー皿（斜め45度）",size=16,anchor="mm"); r.text(d,(800,430),"スプーン",size=16)
r.text(d,(480,110),"湯気",size=16,anchor="mm")
r.arrow(d,(560,380),(520,340))
r.subtitle(d,'基本のカレー、完成です。'); r.finish(img,d,26,"2:40","2:44",O+"cut_26.png")
# cut_27
img,d=r.new(); bowl(d,r.LIGHT,2)
r.band(d,"kotsu","ルウは火を止めて入れる",row=1)
r.band(d,"kotsu","沸騰したらアクを取る",row=2)
r.band(d,"kotsu","底から混ぜて焦げ防止",row=0)
r.subtitle(d,'コツはアク取り、火を止めてルウ、底から混ぜる、の3つ。',lines=['コツはアク取り、', '火を止めてルウ、']); r.finish(img,d,27,"2:44","2:52",O+"cut_27.png")
# cut_28
img,d=r.new()
r.frame_box(d,(400,60,560,160),"C-LOGO")
for s,y,sz in (("シリーズ：",205,26),("3分でわかる 基本の料理",250,32),("基本の肉じゃが",370,28),("基本のオムライス",420,28)):
    d.text((480,y),s,font=r.font(sz),fill="white",stroke_width=3,stroke_fill=r.BROWN,anchor="mm")
r.subtitle(d,'今日もおいしくできました。ほかの料理もぜひ見てくださいね。'); r.finish(img,d,28,"2:52","3:00",O+"cut_28.png")
