import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/_tools")
import rough as r
G=r.GRAY
OUT="/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/cut_%02d.png"
def board(d,box=(250,150,710,400)):
    d.rectangle(box,outline=G,width=3); r.text(d,(box[0]+6,box[1]+4),"まな板",16)
def knife(d,x,y):
    d.polygon([(x,y),(x+110,y-8),(x+110,y+14),(x,y+12)],outline=G,width=2)
    d.rectangle([x+110,y-6,x+170,y+10],outline=G,width=2)
# cut_06 斜め45度手元寄り
img,d=r.new(); board(d,(180,170,780,420))
d.ellipse([360,260,500,350],outline=G,width=3); d.ellipse([380,275,480,335],outline=G,width=2)
r.text(d,(395,350),"玉ねぎ(くし形)",16)
# 猫の手
for i in range(4): d.ellipse([505+i*22,235-(i%2)*10,535+i*22,285],outline=G,width=2)
d.arc([500,240,610,330],180,360,fill=G,width=3); r.text(d,(520,300),"猫の手",16)
knife(d,380,240); r.arrow(d,(300,200),(300,240))
r.band(d,"chui","包丁は猫の手で")   # 0:30–0:35（0:35–0:40 は「くし形＝放射状に切る」）
r.subtitle(d,'玉ねぎはくし形に切ります。押さえる手は猫の手で。'); r.finish(img,d,6,"0:30","0:40",OUT%6)
# cut_07 俯瞰
img,d=r.new(); board(d,(150,110,810,420))
for (x,y) in [(260,230),(380,280),(500,230),(610,290),(700,240)]:
    d.polygon([(x,y),(x+60,y+10),(x+45,y+55),(x-5,y+40)],outline=G,width=2)
r.text(d,(200,350),"にんじん（乱切り）",18); knife(d,330,140)
for i in range(4): d.ellipse([650+i*0,170+i*0,670,190],outline=G)
r.band(d,"normal","乱切り＝回しながら斜めに切る"); r.subtitle(d,'にんじんは乱切り、'); r.finish(img,d,7,"0:40","0:44",OUT%7)
# cut_08 斜め45度 切る→ボウル
img,d=r.new(); board(d,(100,150,500,400))
for (x,y) in [(170,260),(260,300),(340,250),(400,320)]:
    d.rectangle([x,y,x+50,y+45],outline=G,width=2)
r.text(d,(130,360),"じゃがいも（一口大）",16)
d.ellipse([580,260,880,420],outline=G,width=3); d.arc([590,300,870,400],0,180,fill=G,width=2)
r.text(d,(660,330),"ボウルの水",18)
r.arrow(d,(450,280),(590,300))
r.band(d,"normal","一口大＝3cmくらいの大きさ")   # 0:44–0:47（0:47–0:50 は「水にさらす＝切って水につける」）
r.subtitle(d,'じゃがいもは一口大に切って、水にさらします。',lines=['じゃがいもは一口大に切って、','水にさらします']); r.finish(img,d,8,"0:44","0:50",OUT%8)
# cut_09 俯瞰
img,d=r.new(); board(d,(60,100,420,380)); r.text(d,(70,350),"豚こま肉をカット",16)
for (x,y) in [(110,170),(220,210),(150,270),(280,150)]:
    d.polygon([(x,y),(x+70,y+15),(x+55,y+55),(x+5,y+40)],outline=G,width=2)
knife(d,230,300); r.arrow(d,(430,240),(520,240))
d.rectangle([530,110,910,400],outline=G,width=3); r.text(d,(540,115),"バット",16)
for (x,y,l) in [(560,160,"玉ねぎ"),(680,160,"にんじん"),(560,260,"じゃがいも"),(700,270,"豚肉")]:
    d.ellipse([x,y,x+90,y+70],outline=G,width=2); r.text(d,(x+8,y+25),l,15)
r.band(d,"normal","豚肉は食べやすい大きさに"); r.subtitle(d,'豚肉は大きければ、食べやすく切っておきます。',lines=['豚肉は大きければ、', '食べやすく切っておきます']); r.finish(img,d,9,"0:50","1:00",OUT%9)
