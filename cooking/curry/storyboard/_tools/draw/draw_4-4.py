import sys, math
sys.path.insert(0, "/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/_tools")
import rough as r
OUT = "/home/user/kamui-presentation/.worktrees/curry/cooking/curry/storyboard/cut_%02d.png"
G = r.GRAY
CX, CY, R = 480, 270, 150

def pot(d, rim=True):
    d.ellipse([CX-R, CY-R, CX+R, CY+R], outline=G, width=3)
    d.ellipse([CX-R+20, CY-R+20, CX+R-20, CY+R-20], outline=G, width=2)
    # handle: upper right, away from viewer
    d.polygon([(CX+R*0.7, CY-R*0.7), (CX+R*0.7+70, CY-R*0.7-40), (CX+R*0.7+84, CY-R*0.7-22), (CX+R*0.7+14, CY-R*0.7+22)], outline=G, width=2)
    r.text(d, (CX+R*0.7+50, CY-R*0.7-62), "持ち手(奥側)", 14)
def cube(d, x, y, s=22, n=""):
    d.rectangle([x, y, x+s, y+s], outline=G, width=2)
def onion(d, x, y):
    d.arc([x, y, x+34, y+22], 0, 300, fill=G, width=2)
def meat(d, x, y):
    d.polygon([(x,y+10),(x+16,y),(x+36,y+6),(x+40,y+22),(x+14,y+26)], outline=G, width=2)
def spoon(d, x0, y0, x1, y1):
    d.line([(x0,y0),(x1,y1)], fill=G, width=6)
    d.ellipse([x1-14,y1-10,x1+14,y1+10], outline=G, width=3)

# cut_10
img, d = r.new(); pot(d)
for (x,y) in [(400,230),(470,250),(520,210),(430,310)]: onion(d,x,y)
for (x,y) in [(450,300),(380,270),(510,290),(480,200)]: meat(d,x,y)
spoon(d, 560, 360, 470, 270)
r.arrow(d,(380,340),(430,360)) 
r.text(d,(120,150),"真上から（俯瞰）",16); r.text(d,(120,175),"鍋・木べら・玉ねぎ・豚肉",14)
r.num_box(d,"中火",fire="中"); r.band(d,"chui","油はねに注意")   # 1:00–1:06（1:06–1:12 は「中火＝炎の先が鍋底に届く」）
r.subtitle(d,'鍋にサラダ油を中火で熱し、玉ねぎと豚肉を炒めます。'); r.finish(img,d,10,"1:00","1:12",OUT%10)

# cut_11（ざるで水気を切ったじゃがいもを入れる）
img, d = r.new(); pot(d)
for (x,y) in [(400,230),(520,210)]: onion(d,x,y)
for (x,y) in [(450,300),(380,270)]: meat(d,x,y)
for (x,y) in [(420,200),(500,320),(540,260)]: cube(d,x,y)   # potato
for (x,y) in [(380,320),(470,230)]: d.line([(x,y),(x+34,y+10)], fill=G, width=6)  # carrot
# ざる（水気を切ったじゃがいも入り）
d.ellipse([70,190,270,225], outline=G, width=2)
d.arc([70,190,270,330], 0, 180, fill=G, width=3)
for (x,y) in [(110,268),(150,285),(190,285),(230,268),(130,250),(170,262),(210,250)]:
    d.ellipse([x-2,y-2,x+2,y+2], outline=G, width=1)
for (x,y) in [(105,180),(150,176),(200,182)]: cube(d,x,y)
for x in (120,170,220): d.line([(x,342),(x,358)], fill=G, width=2)
r.text(d,(70,128),"ざる（水気を切った",14); r.text(d,(70,148),"じゃがいも）",14)
r.text(d,(70,364),"水が落ちる",12)
r.arrow(d,(285,205),(385,235))
spoon(d, 590, 350, 500, 280)
r.text(d,(660,220),"斜め45度の手元寄り",16)
r.num_box(d,"中火で約3分",fire="中"); r.band(d,"normal","水気を切る＝ざるで水を落とす")
r.subtitle(d,'肉の色が変わったら、じゃがいもは水気を切り、にんじんと一緒に加えます。',lines=['肉の色が変わったら、','じゃがいもは水気を切り、']); r.finish(img,d,11,"1:12","1:22",OUT%11)   # 字幕は2枚: 後半「にんじんと一緒に加えます」

# cut_12
img, d = r.new(); pot(d)
d.ellipse([CX-110,CY-110,CX+110,CY+110], outline=G, width=1)
for (x,y,s) in [(430,250,14),(500,300,18),(520,230,10),(450,320,12),(470,270,22)]:
    d.ellipse([x,y,x+s,y+s], outline=G, width=2)
d.line([(200,120),(200,190)], fill=G, width=3); r.arrow(d,(200,190),(200,235))
r.text(d,(215,130),"水を注ぐ",16)
r.text(d,(600,430),"沸騰（泡）",16)
r.text(d,(120,300),"真上から（俯瞰）",16)
r.num_box(d,"水 箱の表示どおり",fire="中"); r.band(d,"normal","沸騰＝大きな泡がぼこぼこ")
r.subtitle(d,'水を加えて沸騰させ、'); r.finish(img,d,12,"1:22","1:27",OUT%12)

# cut_13
img, d = r.new()
d.ellipse([180,70,780,420], outline=G, width=3)
d.ellipse([220,105,740,385], outline=G, width=2)
for (x,y,s) in [(380,260,30),(470,300,22),(540,240,26)]:
    d.ellipse([x,y,x+s,y+s*0.6], outline=G, width=1)
d.line([(760,110),(600,250)], fill=G, width=7)
d.ellipse([540,230,640,290], outline=G, width=3)
r.arrow(d,(520,320),(430,330))
r.text(d,(60,115),"斜め45度の手元寄り",16); r.text(d,(230,430),"お玉でアクをすくう",14)
r.num_box(d,"中火",fire="中"); r.band(d,"normal","アク＝浮いてくる灰色の泡")   # 1:27–1:29.5（1:29.5–1:32 は コツ「沸騰したらアクを取る」）
r.subtitle(d,'出てきたアクを取ります。'); r.finish(img,d,13,"1:27","1:32",OUT%13)

# cut_14
img, d = r.new(); pot(d)
d.ellipse([CX-R+10, CY-R+10, CX+R-10, CY+R-10], outline=G, width=3)
d.ellipse([CX-12,CY-12,CX+12,CY+12], outline=G, width=2)  # lid knob
d.line([(CX-R+10,CY),(CX+R-10,CY)], fill=G, width=1)
r.arrow(d,(CX,CY-230),(CX,CY-165)); r.text(d,(CX+14,CY-225),"ふたをする",16)
r.text(d,(120,150),"真上から（俯瞰）",16)
r.num_box(d,"弱火で15分",fire="弱"); r.band(d,"normal","弱火＝炎が鍋底に届かない")
r.subtitle(d,'ふたをして弱火で約15分。'); r.finish(img,d,14,"1:32","1:37",OUT%14)

# cut_15
img, d = r.new()
d.ellipse([160,140,800,500], outline=G, width=3)
d.ellipse([200,170,760,470], outline=G, width=2)
# potato in the middle with skewer
d.ellipse([400,260,540,360], outline=G, width=3)
d.line([(700,150),(500,310)], fill=G, width=4)
r.arrow(d,(640,210),(560,270))
r.text(d,(560,150),"竹串",16); r.text(d,(420,375),"じゃがいも",16)
r.text(d,(120,100),"斜め45度の手元寄り",16)
r.num_box(d,"15分後",fire="弱"); r.band(d,"normal","竹串がすっと＝中まで火が通った")
r.subtitle(d,'竹串がすっと通ればOKです。'); r.finish(img,d,15,"1:37","1:42",OUT%15)

# cut_16（ふたを取る→つまみで火を止める）
img, d = r.new()
# stove top view: burner ring + knob in hand
d.ellipse([420,150,680,410], outline=G, width=3); d.ellipse([470,200,630,360], outline=G, width=2)
d.rectangle([140,200,300,340], outline=G, width=3); d.ellipse([190,230,250,290], outline=G, width=3)
d.line([(220,260),(250,260)], fill=G, width=3)
r.text(d,(160,350),"つまみ（OFF）",16)
# hand
d.polygon([(250,120),(330,150),(340,230),(300,250),(240,200)], outline=G, width=2)
r.text(d,(260,100),"手",14)
r.arrow(d,(330,240),(410,300))
r.text(d,(440,430),"火が消える",16)
# ふたを取る（持ち上げたふた）
d.ellipse([700,100,880,170], outline=G, width=3); d.ellipse([772,86,808,108], outline=G, width=2)
r.arrow(d,(640,190),(715,150)); r.text(d,(730,180),"ふたを取る",16)
r.text(d,(400,100),"斜め45度の手元寄り",16)
r.num_box(d,"火を止める",fire="止"); r.band(d,"kotsu","ルウは火を止めて入れる")
r.subtitle(d,'ふたを取って火を止め、'); r.finish(img,d,16,"1:42","1:49",OUT%16)

# cut_17
img, d = r.new(); pot(d)
d.rectangle([380,70,470,120], outline=G, width=2); r.text(d,(385,85),"ルウ(銘柄隠す)",12)
r.arrow(d,(425,125),(440,215))
d.rectangle([420,225,480,250], outline=G, width=2)
spoon(d, 640, 380, 520, 290)
r.text(d,(120,150),"真上から（俯瞰）",16); r.text(d,(120,175),"火は止まっている",14)
r.num_box(d,"火は止めたまま",fire="止"); r.band(d,"kotsu","ルウは火を止めて入れる")
r.subtitle(d,'ルウを割り入れ、よく溶かします。'); r.finish(img,d,17,"1:49","1:56",OUT%17)

# cut_18
img, d = r.new()
d.ellipse([300,100,660,370], outline=G, width=3); d.ellipse([370,160,590,310], outline=G, width=2)
for k in range(12):
    a = 2*math.pi*k/12
    x, y = 480+95*math.cos(a), 235+70*math.sin(a)
    d.polygon([(x-6,y+8),(x,y-14),(x+6,y+8)], outline=G, width=2)
r.text(d,(120,150),"斜め45度の手元寄り",16); r.text(d,(400,378),"弱火の炎（寄り）",16)
r.num_box(d,"弱火で5分",fire="弱")
r.subtitle(d,'再び弱火にかけ、'); r.finish(img,d,18,"1:56","2:03",OUT%18)

# cut_19
img, d = r.new(); pot(d)
spoon(d, 640, 400, 480, 290)
d.arc([CX-90,CY-90,CX+90,CY+90], 20, 300, fill=G, width=3)
r.arrow(d,(CX-60,CY+78),(CX-20,CY+88))
r.text(d,(120,150),"真上から（俯瞰）",16); r.text(d,(120,175),"木べらで鍋底から大きく",14)
r.num_box(d,"弱火",fire="弱"); r.band(d,"kotsu","底から混ぜて焦げ防止")
r.subtitle(d,'鍋底から混ぜながら、とろみをつけます。'); r.finish(img,d,19,"2:03","2:10",OUT%19)
