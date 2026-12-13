import re,glob,collections,os
HERE=os.path.dirname(os.path.abspath(__file__))
D=HERE+os.sep
OUT=os.path.normpath(os.path.join(HERE,'..','絵コンテ.md'))
frags=[]; cuts={}
def mmss(t):
    m,s=t.split(':'); return int(m)*60+int(s)
secs={}
for i in range(1,8):
    txt=open(D+f'frag_4-{i}.md').read().strip().split('\n')
    out=[]
    for l in txt:
        if l.startswith('| cut_'):
            c=[x.strip() for x in l.strip().strip('|').split(' | ')]
            assert len(c)==8,(l,len(c))
            m=re.match(r'(\d+:\d\d)–(\d+:\d\d)',c[1]); a,b=mmss(m[1]),mmss(m[2])
            c[1]=f'{m[1]}–{m[2]}（{b-a}秒）'
            cuts[c[0]]=dict(a=a,b=b,row=c,sec=i)
            l='| '+' | '.join(c)+' |'
        out.append(l)
    frags.append('\n'.join(out))
# ---- usage from frag
def ids(c):
    s=re.sub(r'（[^）]*）','',c)
    return [x.strip() for x in re.split(r'[、,]',s) if x.strip()]
use=collections.defaultdict(set)
for k,v in cuts.items():
    for x in ids(v['row'][6]): use[x].add(int(k[4:]))
# ---- mat
mat=collections.defaultdict(list)
for i in range(1,8):
    for l in open(D+f'mat_4-{i}.md').read().strip().split('\n'):
        c=[x.strip() for x in l.strip().strip('|').split(' | ')]
        assert len(c)==8,l
        mat[c[0]].append(c)
def expand(s):
    r=set()
    for part in re.split(r'[,、]\s*',s):
        part=part.strip()
        m=re.match(r'cut_(\d+)[〜~]\s*(?:cut_)?(\d+)',part)
        if m: r|=set(range(int(m[1]),int(m[2])+1))
        else:
            m=re.match(r'cut_(\d+)',part)
            if m: r.add(int(m[1]))
    return r
mcuts={k:set().union(*[expand(r[3]) for r in v]) for k,v in mat.items()}
diff=[]
for k in sorted(set(mcuts)|set(use)):
    if mcuts.get(k,set())!=use.get(k,set()):
        diff.append((k,sorted(mcuts.get(k,set())-use.get(k,set())),sorted(use.get(k,set())-mcuts.get(k,set()))))
print('DIFF mat-vs-frag:');[print(d) for d in diff]
def fmt(s):
    s=sorted(s); out=[]; i=0
    while i<len(s):
        j=i
        while j+1<len(s) and s[j+1]==s[j]+1: j+=1
        if j-i>=2: out.append(f'cut_{s[i]:02d}〜cut_{s[j]:02d}')
        else: out+= [f'cut_{x:02d}' for x in s[i:j+1]]
        i=j+1
    return ', '.join(out)
OV={ # id: (種類, 内容, 作り方, 備考)
'C-PLATE':('絵','皿（平皿・白 #FFFFFF、横幅900–1100px、接地影つき）。2枚並べ・1皿目・完成品の台などカットごとに使い分ける',None,'担当: オムライスチーム'),
'C-HAND':('絵','手（猫の手・木べらや菜箸を持つ手・持ち手を握る手）、肌 #F5CBA7',None,'担当: 肉じゃがチーム。猫の手は指先を丸めた形がはっきり見えること'),
'C-PAN':('絵','フライパン（俯瞰と45度）',None,'担当: オムライスチーム'),
'C-TELOP':('絵','テロップ帯（通常・コツ・注意）と数値枠の部品（材料カードの土台）',None,'担当: カレーチーム。テロップ段に同時に出すのは1本まで（例外は未解決点を参照）'),
'C-ICON-FF':('絵','早送りアイコン（▶▶）。右上（または右下隅）に小さく表示',None,'共通素材の提案（3本共通にする）。映像組織が仕様決定'),
'C-FIRE':('絵','火加減アイコン（中）',None,'担当: 肉じゃがチーム'),
'C-BG-STOVE-TOP':('絵','コンロの背景（俯瞰）',None,'担当: 肉じゃがチーム'),
'OM-01':('絵','完成オムライス（皿にのせケチャップ済み）。黄 #FFC93C のオムレツ楕円＋ケチャップ #D63A2F の波線。緑 #6BAF5B の飾り（パセリ）は任意。主線こげ茶 #4A2C1A、影1段、左上に白60%のハイライト',None,'cut_02 と cut_22 は C-PLATE 2枚に複製して使う。cooking/omurice/art/OM-01.py と art/out/OM-01.png'),
'C-SE-01':('効果音','包丁のトントン',None,'担当: カレーチーム'),
'C-SE-02':('効果音','炒めるジュー（卵液を流す音も流用）',None,'担当: カレーチーム'),
'C-SE-04':('効果音','コツ表示のチャイム（コツの黄色帯が出るとき。cut_24 は帯3本それぞれで鳴らす想定）',None,'担当: カレーチーム'),
'C-SE-05':('効果音','早送り音（短い上昇スワイプ音）','Python（numpy）で合成・自作','担当: カレーチーム（共通素材）。映像組織が仕様決定'),
'C-BGM-OM':('曲','オムライス用BGM。鉄琴風メロディ＋ピアノ風伴奏。全カットで鳴る（cut_01 で頭からフェードイン）','Python（numpy）で合成・自作（共通BGM仕様 v1、鉄琴風メロディ＋ピアノ風伴奏）。全編一定の控えめな音量、ダッキングなし','映像組織が仕様決定'),
}
rows={}
for k,v in mat.items():
    base=v[0]
    kind,content,how,note=base[1],base[2],base[4],base[7]
    if k in OV:
        o=OV[k]; kind,content=o[0],o[1]
        if o[2]: how=o[2]
        note=o[3]
    # 内容は最長のものを採用（OVなし）
    elif len(v)>1: content=max((r[2] for r in v),key=len)
    cs=use.get(k,set())|mcuts[k]
    if k=='C-BGM-OM': cs=set(range(1,26))
    rows[k]=['| '+' | '.join([k,kind,content,fmt(cs),how,base[5],base[6],note])+' |']
def key(k):
    if k.startswith('OM-SE'): return (1,k)
    if k.startswith('OM-'): return (0,k)
    if k=='C-BGM-OM': return (3,k)
    return (2,k)
order=sorted(rows,key=key)
sub='| SUB-OM | 字幕 | 台本 v2.1 のナレーション欄の文を字幕ルール v1 で区切った字幕（SRT）と焼き込み | cut_02〜cut_25 | Sonnet タスク「字幕 SRT」で作成（cooking/omurice/subtitles/omurice.srt、UTF-8・BOMなし）。焼き込みは動画組み立て時 | 自作 | 自作（本プロジェクト） | 0:00–0:04 は字幕なし |'
matlines=[rows[k][0] for k in order]+[sub]
print('ORDER',order,len(matlines))
import json
json.dump({k:dict(a=v['a'],b=v['b'],row=v['row'],sec=v['sec']) for k,v in cuts.items()},open(D+'cuts.json','w'),ensure_ascii=False)
n=len(cuts); total=sum(v['b']-v['a'] for v in cuts.values())
head=f'''# 3分でわかる 基本のオムライス 絵コンテ v1

- 担当: オムライスチーム
- 元台本: 台本_v2.1.md
- 準拠: 共通テンプレート v1.4／絵コンテ規約 v1.1／字幕ルール v1／絵の描き方ルール v1
- 2人分／16:9（1920×1080）
- カット数: {n}（cut_01〜cut_{n:02d}）
- 合計秒数: {total}秒（0:00–3:00）
- ナレーション音声なし。ナレーション欄の文は最下段の字幕として出す
- 絵はすべて自作（PIL）。外部の画像素材は使わない
- BGM は全編一定の控えめな音量（ダッキングなし）
- テロップ段（字幕の上）に同時に出すテロップは1本まで（cut_24 のみ例外。未解決点を参照）

'''
mhead='## 必要な素材一覧\n\n| 素材ID | 種類（絵/曲/効果音/字幕） | 内容 | 使うカット | 作り方 | 出典URL | ライセンス | 備考 |\n|---|---|---|---|---|---|---|---|\n'
import os
unres=open(D+'unres.md').read() if os.path.exists(D+'unres.md') else '## 未解決点\n\n（未作成）\n'
doc=head+'\n\n'.join(frags)+'\n\n'+mhead+'\n'.join(matlines)+'\n\n'+unres
open(OUT,'w').write(doc)
print(n,total)
