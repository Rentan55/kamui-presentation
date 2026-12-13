import sys
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/_tools")
import rough as r
OUT="/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/cut_%02d.png"
G=r.GRAY
# cut_03 俯瞰
img,d=r.new()
r.num_box(d,"2人分")
d.rectangle([90,110,870,490],outline=r.LIGHT,width=2)
r.text(d,(100,115),"俯瞰（真上から）／自作イラストの材料を並べた図（C-BG-BOARD）",size=14)
# 肉 皿
d.ellipse([130,160,330,290],outline=G,width=3)
for p in [(190,200,250,235),(230,225,290,260),(165,235,225,265)]: d.ellipse(p,outline=G,width=2)
r.text(d,(230,300),"豚こま切れ肉",size=16,anchor="ma")
# 玉ねぎ
d.ellipse([400,170,500,270],outline=G,width=3); d.arc([420,170,480,270],90,270,fill=G,width=2); d.arc([420,170,480,270],270,90,fill=G,width=2)
r.text(d,(450,282),"玉ねぎ",size=16,anchor="ma")
# にんじん
d.polygon([(580,180),(700,205),(585,225)],outline=G,width=3)
r.text(d,(640,240),"にんじん",size=16,anchor="ma")
# じゃがいも
d.ellipse([160,350,250,420],outline=G,width=3); d.ellipse([270,360,350,425],outline=G,width=3)
r.text(d,(255,435),"じゃがいも",size=16,anchor="ma")
# ルウ箱（ぼかし枠）
d.rectangle([450,340,610,440],outline=G,width=3)
r.text(d,(530,390),"ルウ箱",size=16,anchor="mm")
r.text(d,(530,450),"カレールウ（箱）",size=16,anchor="ma")
# 計量カップ 水
d.rectangle([690,330,770,440],outline=G,width=3); d.line([(690,380),(770,380)],fill=G,width=2)
r.text(d,(730,450),"水（計量カップ）",size=16,anchor="ma")
r.subtitle(d,'材料は豚こま肉、玉ねぎ、にんじん、'); r.finish(img,d,3,"0:10","0:15",OUT%3)

# cut_04 材料カード
img,d=r.new()
r.num_box(d,"2人分")
x0,y0,x1,y1=150,100,910,490
d.rectangle([x0,y0,x1,y1],outline=G,width=3)
r.text(d,(x0+14,y0+6),"材料カード（図版）",size=15)
cx=[x0+20,x0+210,x0+480]
rows=[("材料","分量","備考"),("豚こま切れ肉","約125g",""),("玉ねぎ","1/2個（約100g）","くし形切り"),("にんじん","1/4本（約50g）","乱切り"),("じゃがいも","1個（約150g）","一口大・水にさらす"),("ご飯","2皿分（炊いておく）","")]
y=y0+36
for i,row in enumerate(rows):
    for c,t in zip(cx,row): r.text(d,(c,y),t,size=19,fill=(0,0,0) if i==0 else G)
    y+=34
    d.line([(x0+10,y-5),(x1-10,y-5)],fill=r.LIGHT)
r.text(d,(x0+20,y+4),"調味料:",size=19)
for t in ["サラダ油 大さじ1/2","水・カレールウ 2皿分（箱の表示どおり）"]:
    y+=30; r.text(d,(x0+40,y+4),t,size=17)
r.band(d,"normal","大さじ1＝15ml")
r.subtitle(d,'じゃがいも、カレールウと水です。'); r.finish(img,d,4,"0:15","0:20",OUT%4)

# cut_05 箱の裏に寄る
img,d=r.new()
d.rectangle([120,90,840,470],outline=G,width=3)
r.text(d,(130,96),"ルウの箱の裏（図形で描いた箱・銘柄なし）",size=15)
r.frame_box(d,(140,115,400,185),"無地（銘柄なし）")
d.rectangle([140,210,820,450],outline=G,width=2)
r.text(d,(160,220),"分量表（図）",size=17)
for i,t in enumerate(["水 ○○ml","ルウ ○○g","（表の「2皿分」の行に寄る）"]):
    r.text(d,(180,255+i*34),t,size=18)
d.rectangle([160,252,520,284],outline=G,width=3)
r.arrow(d,(700,150),(540,265))
r.text(d,(705,140),"ズームイン",size=15)
r.band(d,"normal","ルウ＝固形のカレーのもと")   # 0:20–0:25（0:25–0:30 は「ルウと水は箱の表示どおり」）
r.subtitle(d,'ルウと水の量は、箱に書いてある量に合わせます。',lines=['ルウと水の量は、', '箱に書いてある量に合わせます']); r.finish(img,d,5,"0:20","0:30",OUT%5)
