# 絵コンテ作成ツール (_tools)

絵コンテ（cut_XX.png と 絵コンテ.md）を再生成するためのスクリプトと制作記録です。

- `rough.py` : ラフ画の共通描画ヘルパー（`draw_cut`）。フォントは環境の IPAゴシック（/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf）。外部素材は使いません。
- `draw_4-1.py` 〜 `draw_4-7.py` : 区分ごとのラフ画描画スクリプト。実行すると一つ上の storyboard/ に cut_XX.png を出力します。
- `build.py` : frag/mat を統合して storyboard/絵コンテ.md を生成します（cuts.json・unres.md は任意で同フォルダを使用）。
- `frag_4-N.md` / `mat_4-N.md` / `delta_common.md` / `delta2.md` : 区分ごとのカット断片・素材メモ・差分の記録（build.py の入力を兼ねる）。

実行方法: `cd _tools && python3 draw_4-1.py`（他区分も同様）、`python3 build.py`。
スクリプトは自身の場所から相対パスで動作し、どこから実行しても同じ結果になります。
