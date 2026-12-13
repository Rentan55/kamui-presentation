import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/_tools")
import rough as r
O="/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/"
G=r.GRAY
def plate(d):
    d.ellipse((230,70,730,400),outline=G,width=3)
    d.ellipse((270,105,690,365),outline=G,width=2)
    r.text(d,(440,375),"皿",size=16)
# cut_23
img,d=r.new(); plate(d)
d.ellipse((290,140,470,330),outline=G,width=3); r.text(d,(340,225),"ご飯",size=18)
d.ellipse((510,150,670,320),outline=G,width=2,fill=None); r.text(d,(560,225),"空き",size=16)
# しゃもじで炊いておいたご飯をよそう
d.ellipse((90,190,170,260),outline=G,width=3); d.line((60,140,110,205),fill=G,width=5)
r.arrow(d,(175,225),(285,225)); r.text(d,(70,270),"しゃもじ",size=16); r.text(d,(60,295),"炊いたご飯をよそう",size=14)
r.text(d,(40,60),"真上から（俯瞰）",size=16)
r.band(d,"normal","ご飯は片側に寄せて盛る")
r.subtitle(d,'温かいご飯を片側に寄せて盛り、'); r.finish(img,d,23,"2:25","2:29",O+"cut_23.png")
# cut_24
img,d=r.new(); plate(d)
d.ellipse((290,140,470,330),outline=G,width=3); r.text(d,(340,225),"ご飯",size=18)
d.ellipse((520,160,660,310),outline=G,width=3); r.text(d,(550,225),"カレー",size=18)
d.ellipse((740,90,800,140),outline=G,width=3); d.line((800,115,860,60),fill=G,width=3); r.text(d,(730,145),"お玉",size=16)
r.arrow(d,(740,130),(640,200))
r.text(d,(40,60),"真上から（俯瞰）",size=16)
r.band(d,"normal","ご飯は片側に寄せて盛る")
r.subtitle(d,'空いたところにカレーをかけます。'); r.finish(img,d,24,"2:29","2:33",O+"cut_24.png")
# cut_25
img,d=r.new()
d.ellipse((150,100,810,430),outline=G,width=3)
d.ellipse((200,140,760,390),outline=G,width=2)
d.ellipse((230,170,420,360),outline=G,width=2); r.text(d,(300,255),"ご飯",size=18)
d.ellipse((440,180,740,380),outline=G,width=2); r.text(d,(560,360),"カレー",size=16)
d.rectangle((470,200,540,250),outline=G,width=3); r.text(d,(475,255),"じゃがいも",size=14)
d.ellipse((560,215,640,265),outline=G,width=3); r.text(d,(570,270),"にんじん",size=14)
d.polygon([(650,200),(710,215),(700,265),(640,255)],outline=G,width=3); r.text(d,(655,150),"肉",size=16)
r.arrow(d,(600,60),(580,190))
r.text(d,(40,60),"斜め45度の手元寄り",size=16)
r.band(d,"normal","具を上にのせて見せる")
r.subtitle(d,'具を上にのせると、おいしそうに見えます。'); r.finish(img,d,25,"2:33","2:40",O+"cut_25.png")
