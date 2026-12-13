import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rough import draw_cut
OUT=os.path.normpath(os.path.join(HERE, '..')) + os.sep
K=[('kotsu','卵は半熟で火を止める')]
# cut_17: 俯瞰
draw_cut(OUT+'cut_17.png','cut_17','2:10','2:17',
 shapes=[('rect',(240,80,720,375),'C-BG-STOVE-TOP'),
         ('ellipse',(330,150,630,350),'C-PAN（俯瞰）'),('ellipse',(380,185,570,315),'半熟の卵'),
         ('rect',(630,235,715,265),'持ち手'),
         ('line',[(440,365),(510,265)],None),('line',[(455,368),(525,268)],None),('rect',(425,340,480,375),'C-HAND'),
         ('polygon',[(250,300),(270,340),(290,300),(270,285)],'C-FIRE（中）'),
         ('polygon',[(660,95),(660,125),(685,110)],None),('polygon',[(686,95),(686,125),(711,110)],None),
         ('rect',(652,88,718,132),None)],
 numeric=['約1分後'], arrows=[((420,200),(500,200)),((500,200),(430,250))],
 subtitle='表面がまだとろっとした／半熟になったら、', note='俯瞰・約2倍速・時間は仮')
# cut_18: 斜め45度
draw_cut(OUT+'cut_18.png','cut_18','2:17','2:21',
 shapes=[('rect',(240,80,720,375),'C-BG-STOVE-45'),
         ('ellipse',(380,230,500,330),'つまみ（PIL）'),('line',[(440,235),(440,265)],None),
         ('polygon',[(520,200),(620,215),(640,280),(560,310),(510,270)],'C-HAND'),
         ('polygon',[(300,300),(320,340),(340,300),(320,280)],'C-FIRE')],
 telops=K, arrows=[((400,220),(480,220)),((330,290),(320,320))],
 subtitle='火を止めて、', note='斜め45度・Fireが縮んで消える')
# cut_19: 俯瞰
draw_cut(OUT+'cut_19.png','cut_19','2:21','2:25',
 shapes=[('rect',(240,80,720,375),'C-BG-STOVE-TOP'),
         ('ellipse',(290,130,590,340),'C-PAN（俯瞰）'),('ellipse',(335,165,545,305),'半熟の卵'),
         ('ellipse',(400,205,480,265),'ライス'),('rect',(585,225,700,255),'持ち手'),
         ('ellipse',(570,95,700,170),'C-PLATE(1皿目)'),('line',[(640,180),(660,215)],None)],
 telops=K, arrows=[((600,150),(490,225))],
 subtitle='真ん中にライスをのせます', note='俯瞰・1皿目のライスをスプーンで')
