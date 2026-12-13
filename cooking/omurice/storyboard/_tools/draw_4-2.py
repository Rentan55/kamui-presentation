import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rough import draw_cut
O=os.path.normpath(os.path.join(HERE, '..')) + os.sep
def eggs(lbl=True):
    return [('ellipse',(300+i*80,125,365+i*80,195),'卵' if (lbl and i==0) else None) for i in range(4)]
draw_cut(O+'cut_03.png','cut_03','0:10','0:16',
 shapes=eggs()+[('ellipse',(250,235,390,350),'ご飯'),('rect',(410,250,510,330),'鶏もも肉'),
  ('ellipse',(530,250,610,330),'玉ねぎ'),('rect',(640,200,710,310),'牛乳')],
 numeric=['2人分 ご飯300g','鶏もも肉120g 玉ねぎ80g'],
 subtitle='材料は2人分。ご飯300g、／鶏もも肉120g、',
 note='俯瞰（PIL自作の食材を1画面に並べる）')
draw_cut(O+'cut_04.png','cut_04','0:16','0:21',
 shapes=eggs()+[('ellipse',(250,235,390,350),None),('rect',(410,250,510,330),None),
  ('ellipse',(530,250,610,330),'玉ねぎ'),('rect',(640,200,710,310),'牛乳'),
  ('rect',(285,112,695,208),None)],
 numeric=['卵4個 牛乳大さじ2'],
 subtitle='玉ねぎ80g、卵4個、／牛乳大さじ2',
 note='俯瞰（卵・牛乳を強調／他は減光／ゆっくりズームイン）')
draw_cut(O+'cut_05.png','cut_05','0:21','0:30',
 shapes=[('rect',(250,235,350,325),'バター'),('rect',(390,130,470,350),'ケチャップ'),
  ('rect',(520,250,590,330),'塩こしょう'),('rect',(620,190,690,350),'油')],
 numeric=['バター20g ケチャップ大さじ4','塩こしょう少々'],
 subtitle='調味料は、バター20g、／ケチャップ大さじ4、',
 arrows=[((440,362),(690,362))],
 note='俯瞰（調味料を並べる／左→右へパン／字幕2枚）')
