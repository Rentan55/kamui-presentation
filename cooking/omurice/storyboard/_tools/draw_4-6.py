import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rough import draw_cut
from PIL import Image, ImageDraw, ImageFont
O=os.path.normpath(os.path.join(HERE, '..')) + os.sep
draw_cut(O+'cut_20.png','cut_20','2:25','2:29',
 shapes=[('ellipse',(260,140,620,340),'C-PAN（45度）'),
         ('line',[(620,230),(715,260)],None),('line',[(620,250),(715,285)],None),
         ('ellipse',(310,185,540,300),'卵 #FFC93C'),
         ('ellipse',(370,210,480,270),'ケチャップライス'),
         ('rect',(250,90,330,150),'C-HAND 菜箸'),('rect',(560,90,640,150),'C-HAND 菜箸')],
 arrows=[((300,150),(360,200)),((590,150),(520,200))],
 telops=[('normal','卵の両端をかぶせて返す')],
 subtitle='卵の両端をかぶせ、',
 note='斜め45度の手元寄り')
draw_cut(O+'cut_21.png','cut_21','2:29','2:33',
 shapes=[('ellipse',(260,150,600,340),'C-PAN（45度）'),
         ('ellipse',(290,185,570,310),'C-PLATE 1皿目'),
         ('line',[(600,250),(690,280)],None),('line',[(600,270),(690,300)],None),
         ('rect',(650,290,730,360),'C-HAND 握る')],
 arrows=[((300,110),(520,110)),((520,110),(520,150))],
 telops=[('chui','熱いので持ち手を握る')],
 subtitle='お皿をそえて／くるっと返します',
 note='斜め45度の手元寄り')
draw_cut(O+'cut_22.png','cut_22','2:33','2:40',
 shapes=[('ellipse',(250,110,400,230),'C-PAN'),('ellipse',(440,110,590,230),'C-PLATE'),
         ('ellipse',(290,250,440,370),'OM-01'),('ellipse',(470,250,620,370),'OM-01'),
         ('rect',(640,150,690,330),'ケチャップ #D63A2F')],
 numeric=['2人分目 早送り'],
 arrows=[((405,170),(435,170))],
 telops=[('normal','2人分目も同じように')],
 subtitle='2人分目も同じように焼き、',
 note='真上から（俯瞰）。字幕2枚')
im=Image.open(O+'cut_22.png'); d=ImageDraw.Draw(im)
d.rectangle((790,60,880,110),outline=(130,130,130),width=2)
d.text((796,76),'C-ICON-FF',font=ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',14),fill=(130,130,130))
im.save(O+'cut_22.png')
