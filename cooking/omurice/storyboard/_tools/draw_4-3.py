import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rough import draw_cut
O=os.path.normpath(os.path.join(HERE, '..')) + os.sep
# cut_06 斜め45度の手元寄り（主役 x240-720,y80-375）
draw_cut(O+'cut_06.png','cut_06','0:30','0:42',
 shapes=[('polygon',[(260,330),(700,330),(730,190),(290,190)],'まな板(OM-10)'),
  ('ellipse',(440,215,540,285),'玉ねぎ'),
  ('rect',(300,200,400,280),'C-HAND 猫の手'),
  ('rect',(560,215,700,255),'C-KNIFE(刃は横向き)')],
 telops=[('chui','包丁は猫の手で')],
 subtitle='玉ねぎはみじん切りに、／押さえる手は、',
 arrows=[((620,150),(620,185))], note='斜め45度の手元寄り・字幕2枚')
# cut_07 俯瞰
draw_cut(O+'cut_07.png','cut_07','0:42','0:52',
 shapes=[('rect',(250,110,540,350),'C-BG-BOARD'),
  ('rect',(280,150,370,230),'鶏肉'),
  ('rect',(410,160,520,200),'C-KNIFE'),
  ('rect',(580,180,710,330),'バット(OM-11)'),
  ('rect',(600,230,640,260),None),('rect',(650,250,690,280),None)],
 numeric=['鶏もも肉 1.5cm角'], telops=[],
 subtitle='鶏もも肉は1.5cm角に／切ります',
 arrows=[((545,260),(575,260))], note='真上から（俯瞰）・C-HAND・C-ICON-FF')
# cut_08 俯瞰
draw_cut(O+'cut_08.png','cut_08','0:52','1:00',
 shapes=[('ellipse',(250,170,470,330),'ボウル1(OM-12)'),
  ('ellipse',(500,170,720,330),'ボウル2(OM-12)'),
  ('ellipse',(290,100,330,140),'卵'),('ellipse',(340,100,380,140),'卵'),
  ('rect',(400,90,440,150),'牛乳'),
  ('line',[(640,100),(560,230)],None),('line',[(655,110),(575,240)],'菜箸'),
  ('rect',(650,95,720,140),'C-HAND')],
 telops=[('normal','卵2個＋牛乳大さじ1×2')],
 subtitle='卵は1人分ずつ、／2個と牛乳大さじ1で溶きます',
 arrows=[((475,250),(495,250))], note='真上から（俯瞰）')
