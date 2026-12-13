import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/_tools")
import rough as r
G=r.GRAY
OUT="/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/cut_%d.png"
def pot(d,cx,cy,rx,ry):
    d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),outline=G,width=3)
    d.ellipse((cx-rx+22,cy-ry+16,cx+rx-22,cy+ry-16),outline=G,width=2)
    r.text(d,(cx-14,cy-ry-24),"鍋",size=16)
def bubbles(d,cx,cy,n,seed=1,sx=150,sy=75,k=(160,85)):
    import random; random.seed(seed)
    for _ in range(n):
        x=cx+random.randint(-sx,sx); y=cy+random.randint(-sy,sy)
        if ((x-cx)/k[0])**2+((y-cy)/k[1])**2<1:
            rr=random.randint(5,11); d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=G,width=2)
# cut_20
img,d=r.new()
pot(d,480,290,230,140)
bubbles(d,480,290,14)
# small insets: 3 stills
for i,(n,x) in enumerate([(4,560),(9,640),(16,720)]):
    pass
# 3 thumbnails strip right-top
for i,n in enumerate([3,8,16]):
    x0=690; y0=70+i*95
    d.rectangle((x0,y0,x0+120,y0+80),outline=G,width=2)
    bubbles(d,x0+60,y0+40,n*2,seed=i+3,sx=45,sy=28,k=(50,32))
    if i<2: r.arrow(d,(x0+60,y0+82),(x0+60,y0+93),width=2)
r.text(d,(690,52),"静止画3枚→泡が増える",size=13)
# clock icon
d.ellipse((90,170,150,230),outline=G,width=3); d.line((120,200,120,180),fill=G,width=3); d.line((120,200,135,206),fill=G,width=3)
r.text(d,(78,236),"時計+早送り▶▶",size=13)
# wooden spoon at screen edge, hand (left-bottom)
d.line((250,470,360,330),fill=G,width=8)
d.ellipse((235,455,275,495),outline=G,width=3)
r.text(d,(150,480),"手元・木べら(画面端)",size=14)
r.text(d,(360,92),"俯瞰・人は鍋の前にいる",size=14)
# ふたはしない（ふたに×）
d.ellipse((110,100,200,128),outline=G,width=2); d.ellipse((145,92,165,102),outline=G,width=2)
d.line((105,95,205,133),fill=G,width=3); d.line((105,133,205,95),fill=G,width=3)
r.text(d,(110,138),"ふたはしない",size=16)
r.num_box(d,"5分後",fire="弱")
r.subtitle(d,'このまま約5分煮込みます。'); r.finish(img,d,20,"2:10","2:15",OUT%20)
# cut_21
img,d=r.new()
pot(d,400,290,230,140)
bubbles(d,400,290,6,seed=7)
# spoon stirring bottom
d.line((330,300,230,440),fill=G,width=8); r.text(d,(150,440),"木べら(底から混ぜる)",size=14)
r.arrow(d,(420,330),(480,290))
# ladle lifting
d.line((560,150,700,330),fill=G,width=7)
d.ellipse((520,110,590,160),outline=G,width=3)
r.text(d,(600,90),"お玉でとろみ",size=14)
d.line((545,160,545,200),fill=G,width=2)
r.text(d,(330,108),"斜め45度の手元寄り",size=14)
r.num_box(d,"弱火",fire="弱"); r.band(d,"normal","とろみ＝汁がもったりした状態")
r.subtitle(d,'時々底から混ぜ、'); r.finish(img,d,21,"2:15","2:20",OUT%21)
# cut_22
img,d=r.new()
pot(d,420,250,210,120)
# stove front, knob and hand
d.rectangle((200,370,640,430),outline=G,width=3)
d.ellipse((400,380,440,420),outline=G,width=3); d.line((420,385,420,400),fill=G,width=3)
r.text(d,(380,435),"コンロのつまみ",size=14)
# hand
d.polygon([(560,300),(520,350),(470,385),(450,400),(500,420),(560,380),(600,330)],outline=G,width=3)
r.arrow(d,(560,330),(448,396))
r.text(d,(680,110),"斜め45度の手元寄り",size=14)
r.text(d,(680,135),"火が止まる(炎が消える)",size=14)
r.num_box(d,"火を止める",fire="止"); r.band(d,"normal","とろみがついたら火を止める")
r.subtitle(d,'とろみがついたら火を止めます。'); r.finish(img,d,22,"2:20","2:25",OUT%22)
