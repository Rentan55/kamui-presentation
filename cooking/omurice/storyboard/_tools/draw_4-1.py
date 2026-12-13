import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rough import draw_cut
OUT=os.path.normpath(os.path.join(HERE, '..')) + os.sep
draw_cut(OUT+'cut_01.png','cut_01','0:00','0:04',
  shapes=[('ellipse',(250,110,710,370),'C-PLATE'),
          ('ellipse',(300,140,660,330),'OM-01'),
          ('line',[(360,230),(410,250),(460,220),(520,260),(580,235)],None),
          ('rect',(330,160,630,310),None)],
  center_title='3分でわかる 基本のオムライス',
  arrows=[((260,360),(320,320)),((700,360),(640,320))],
  note='斜め45度／ゆっくりズームイン', subtitle=None)
draw_cut(OUT+'cut_02.png','cut_02','0:04','0:10',
  shapes=[('ellipse',(245,170,475,320),'C-PLATE'),
          ('ellipse',(270,190,450,295),'OM-01'),
          ('ellipse',(485,170,715,320),'C-PLATE'),
          ('ellipse',(510,190,690,295),'OM-01')],
  numeric=['2人分','調理 約20分'],
  note='斜め45度・引き／皿2枚', subtitle='2人分を、約20分で作ります')
