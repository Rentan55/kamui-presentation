import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rough import draw_cut, f, GRAY, BROWN
from PIL import Image, ImageDraw
import os
OUT=os.path.normpath(os.path.join(HERE, '..')) + os.sep
os.makedirs(OUT, exist_ok=True)

# cut_23: 斜め45度の寄り。手前 OM-02 / 奥 OM-01
draw_cut(OUT+'cut_23.png','cut_23','2:40','2:44',
 shapes=[('ellipse',(460,110,700,200),'OM-01(C-PLATE)'),
         ('ellipse',(500,125,660,185),None),
         ('ellipse',(250,175,620,370),'C-PLATE'),
         ('ellipse',(290,200,580,340),None),
         ('polygon',[(360,270),(430,225),(500,270),(430,315)],'断面:黄卵/赤ライス'),
         ('line',[(430,225),(430,315)],None),
         ('polygon',[(520,150),(600,130),(610,150),(540,180)],'スプーン(PIL)')],
 numeric=['2人分'], subtitle='基本のオムライス、完成です', note='斜め45度の手元寄り')

# cut_24: クリーム無地＋コツ帯3本
draw_cut(OUT+'cut_24.png','cut_24','2:44','2:52',
 shapes=[],
 telops=[('kotsu','卵は半熟で火を止める'),('kotsu','ケチャップは先に炒める'),('kotsu','ご飯は温かいものを使う')],
 subtitle='ご飯は温かく、／ケチャップは先に、卵は半熟で', note='クリーム無地')

# cut_25: エンディングカード
p=OUT+'cut_25.png'
draw_cut(p,'cut_25','2:52','3:00',
 shapes=[('rect',(380,50,580,150),'C-LOGO')],
 subtitle='今日もおいしくできました／ほかの料理もぜひ見てくださいね', note=None)
im=Image.open(p); d=ImageDraw.Draw(im)
def ct(t,y,sz):
    ft=f(sz); w=d.textlength(t,font=ft); d.text(((960-w)/2,y),t,font=ft,fill=BROWN)
ct('シリーズ：',165,22); ct('3分でわかる 基本の料理',195,28)
d.rectangle((330,280,630,370),outline=GRAY,width=2)
ct('基本の肉じゃが',292,26); ct('基本のカレー',330,26)
d.text((336,266),'料理名枠 y280–370',font=f(12),fill=GRAY)
im.save(p)
