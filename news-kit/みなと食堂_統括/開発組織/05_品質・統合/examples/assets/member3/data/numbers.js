// 数字カードのデータ。value は最終値、dec は小数点以下の桁数、comma は桁区切り（true/false）。
window.SLIDE_DATA = {
  "title": "今月の主要数字",
  "lead": "※サンプルデータです。数値・ラベル・比較の基準を差し替えてください。",
  "cards": [
    { "label": "売上（月次）",     "value": 1280, "dec": 0, "comma": true,  "unit": "万円", "delta": "▲ 前月比 +12%",       "dir": "up",   "sub": "比較：前月 1,143万円" },
    { "label": "新規のお客さま",   "value": 86,   "dec": 0, "comma": false, "unit": "人",   "delta": "▲ 前月比 +7人",       "dir": "up",   "sub": "比較：前月 79人" },
    { "label": "平均の待ち時間",   "value": 9.5,  "dec": 1, "comma": false, "unit": "分",   "delta": "▼ 前月比 +1.5分（悪化）", "dir": "down", "sub": "ピーク時間帯の悪化が主因（仮）" },
    { "label": "お客さま満足度",   "value": 4.3,  "dec": 1, "comma": false, "unit": "/ 5",  "delta": "▲ 前月比 +0.1",       "dir": "up",   "sub": "回答数 214件（仮）" }
  ],
  "footnote": "出典：社内集計（仮）。数値は公開前に担当者の確認が必要です。"
};
