# カレー 引き継ぎメモ（HANDOFF）

映像組織 カレーチームの記録担当が、作業を別のセッションに引き継ぐために書いたメモ。事実は git log とファイルから確認した。

## 1. ブランチ名

- ブランチ: `cooking/curry`（worktree: `.worktrees/curry`、元のコミット `a228046` から分岐）
- このメモを書く前の HEAD: `ec0b757c7906ec3bbae561506b7aeab14e813b88`（「カレー: 絵 4-4 調理（本番カラー）」）
- このメモのコミットは、このファイル（HANDOFF.md）を含むコミット（コミット ID はこのファイルに追記できないので `git log -1 -- cooking/curry/HANDOFF.md` で確認する）
- まだ push していない。push・PR はユーザー本人の確認が必要

## 2. 成果物の場所の一覧

| 種類 | 場所 | 備考 |
|---|---|---|
| 台本 | `cooking/curry/台本_v2.md`、`台本_v2.1.md`、`台本_v2.2.md` | v2.2 が正。v2・v2.1 は履歴として残す |
| 絵コンテ | `cooking/curry/storyboard/絵コンテ.md` | 28カット・180秒 |
| ラフ画 | `cooking/curry/storyboard/cut_01.png`〜`cut_28.png` | 白黒の線画。動画には入れない |
| 絵コンテ閲覧ページ | `storyboard/絵コンテ.html`、`絵コンテ_cut01.html` | 描画道具は `storyboard/_tools/`（rough.py、draw/） |
| カラー本番絵（素材） | `cooking/curry/art/CU-xx.py` と `art/out/CU-xx.png` | 素材ごとの描画スクリプトと出力 |
| キーフレーム | `cooking/curry/art/cuts/cut_XX_N.png` | カットごとのキーフレーム |
| 指示書 | `cooking/curry/art/cuts/cut_XX.json` | 動き（zoom・crossfade など）の指示 |
| 合成スクリプト | `cooking/curry/art/cuts/compose_4-1.py`〜`compose_4-7.py` | 区分ごとにキーフレームを合成 |
| 単体スクリプト | `cooking/curry/art/standalone/` | cut_03・cut_04・cut_26 |
| カラー試作 | `cooking/curry/art/trial/` | cut_01 のカラー試作（画風の基準）と `カラー試作_cut01.html` |
| 共通素材 | `cooking/common/*.py` と `cooking/common/out/` | すべてカレー用 本番＝3本の基準 |
| BGM | `cooking/curry/audio/bgm.py`、`bgm_info.txt` | `bgm_curry.wav` はコミット対象外。`python3 cooking/curry/audio/bgm.py --out cooking/curry/audio/bgm_curry.wav` で再生成 |
| 効果音 | `cooking/common/out/C-SE-01.wav`〜`C-SE-06.wav`、`C-SE_info.txt` | 生成は `cooking/common/C-SE.py` |
| 字幕 | `cooking/curry/subtitles/curry.srt`、`overlays.json`、`make_subtitles.py` | 29枚 |
| プレビュー | `cooking/curry/preview/` | `make_preview.py`、`opening10.py`、HTML 2つ。MP4（curry_preview.mp4・curry_opening10.mp4）はコミット対象外なので再生成 |

## 3. 28カットのカラー本番絵

完成: cut_01〜cut_28 の全28カット。未完成なし。ラフ画（白黒の線画）は動画に入れない決まり（共通規約 v1.6）。

| カット | キーフレーム枚数 | カット | キーフレーム枚数 |
|---|---|---|---|
| cut_01 | 4 | cut_15 | 3 |
| cut_02 | 2 | cut_16 | 3 |
| cut_03 | 1 | cut_17 | 2 |
| cut_04 | 1 | cut_18 | 2 |
| cut_05 | 1 | cut_19 | 2 |
| cut_06 | 2 | cut_20 | 3 |
| cut_07 | 2 | cut_21 | 2 |
| cut_08 | 2 | cut_22 | 2 |
| cut_09 | 3 | cut_23 | 2 |
| cut_10 | 2 | cut_24 | 2 |
| cut_11 | 2 | cut_25 | 2 |
| cut_12 | 2 | cut_26 | 2 |
| cut_13 | 2 | cut_27 | 1 |
| cut_14 | 2 | cut_28 | 1（エンディングカード） |

## 4. 残りの工程と順番

1. 直し: 下の「注意点」の直しが必要なもの。特に cut_26 の湯気。
2. 動画の組み立て（Sonnet タスク「動画 組み立て」）
   - 1920×1080・30fps・H.264＋AAC 48kHz・180秒±5秒
   - キーフレームと cut_XX.json の動き（zoom・crossfade）＋ overlays.json の文字（C-TELOP の関数で title / telop / number_box / subtitle を重ねる）＋ BGM（ダッキングなし）＋ 効果音（overlays.json の se）
   - 字幕は焼き込み、SRT も別に残す
   - 出力 `curry_v1.mp4`
3. 品質チェック（Sonnet タスク「品質チェック」）
   - 方針書の7項目: 尺・構成・正確性・コツ3つ・統一感・権利・安全
   - 初めて作る人向けの観点: 用語の説明・火加減アイコン・手順の抜け
4. 届け方
   - A（基本）: 非公開 Artifact に MP4 をファイルとして同梱し video タグで再生。1ファイル 15MB まで。1080p で入らなければ 720p プレビュー版
   - B: 組み立てスクリプト一式を統括へ送る
5. 代表3カット（cut_10・cut_17・cut_25）のカラー版と描画スクリプトを統括と映像組織に送る（まだ送っていない）
6. 「途中プレビュー カレー」（ラフ画入り）をカラー版で同じリンクに差し替える

## 5. 公開済み Artifact の一覧

すべて非公開（共有設定は変えていない）。

| 名前 | slug | URL | 用途 |
|---|---|---|---|
| 絵コンテ カレー カット1 | E4ni6fg9gHaCddVhoHcQX9 | https://claude.ai/artifact/E4ni6fg9gHaCddVhoHcQX9 | 絵コンテ（ラフ）カット1の閲覧ページ |
| 絵コンテ カレー | H5NEM8xWygUxoy4bsUc1vE | https://claude.ai/artifact/H5NEM8xWygUxoy4bsUc1vE | 絵コンテ（ラフ）全28カットの閲覧ページ（版2・小修正後）。元ファイル `storyboard/絵コンテ.html` |
| カラー試作 カレー カット1 | 7nyqA89ZBd5HKepqbYZqKT | https://claude.ai/artifact/7nyqA89ZBd5HKepqbYZqKT | 色と画風の確認用（ユーザー OK 済み、3本共通の画風の基準）。元ファイル `art/trial/カラー試作_cut01.html` |
| 途中プレビュー カレー | JZsxxZtUb4qgaGFiMGyCV8 | https://claude.ai/artifact/JZsxxZtUb4qgaGFiMGyCV8 | 180秒の途中プレビュー。本番絵は1カットだけで残りはラフ画（規約違反になったため、カラー版で同じリンクに差し替える必要あり）。元ファイル `preview/途中プレビュー.html`＋`curry_preview.mp4` |
| 途中プレビュー カレー 冒頭10秒 | L8oWM7TiUtwuKTjKFETFMo | https://claude.ai/artifact/L8oWM7TiUtwuKTjKFETFMo | 0:00–0:10 のプレビュー（ユーザー OK 済み）。元ファイル `preview/途中プレビュー_冒頭10秒.html`＋`curry_opening10.mp4`（`opening10.py` で再生成） |

同じリンクのまま更新するには、Artifact を同じファイルパスから再公開する（別セッションからは URL を指定して再公開）。

## 6. 冒頭10秒にカラーでないカットが入っているか

入っていない。cut_01・cut_02 とも `opening10.py` が描いたカラーで、ラフ画なし。ただし `opening10.py` の絵は本番のキーフレーム（`art/cuts/cut_01_*`・`cut_02_*`）とは別に描いた簡易版。本番の組み立てでは `art/cuts` のキーフレームを使う。

## 7. 注意点

- 指示書 cut_XX.json の keyframes の from/to は、担当によって「動画全体の通し秒」で書いてある（cut_06〜09・cut_23〜26 など）。組み立ては通し秒・カット内秒の両方を読めるようにする（from が start 以上なら通し秒とみなす等）。
- 仕様外の拡張: cut_23・cut_24 の `"sprites"`（しゃもじ・お玉の移動。file・anchor・path）、cut_02 の keyframes 内の `"zoom"`、cut_22 の `"transition":"cut"`。組み立てで対応しないと道具が出ない・動きが変わる。
- cut_28 の file は `../../../common/out/C-ENDCARD_curry.png`（cuts フォルダからの相対）。
- 湯気: 統括の指摘で cut_26 の湯気が太く濃く料理に重なり「白いミミズ」に見える。直し方は、下端を料理の上端（y 約430）より上に、帯の幅を今の約6割、線を細め、塗りを白70%くらいの半透明、ふんわり立ちのぼる形。同じ C-STEAM を使う cut_01・cut_15・cut_25 も同じ見直しが要るか確認。直すなら共通素材 C-STEAM 側を直すのが筋。
- 冒頭10秒で気づいた点: cut_02 の鍋→お玉の切替で 0.3 秒間2枚が重なって見える（本番の組み立てで切替を調整）。
- 絵の気になる点（品質チェックで判断）
  - cut_16_2 の手の指先が y 約770（テロップ段の上端付近）
  - cut_12 の計量カップ上端が y 約150
  - cut_17 の数値枠が背景のコンロの角に重なる
  - cut_15・cut_18 は拡大切り出しで線が少しぼやける
  - cut_09 は「左で切る→右のバット」ではなく、切った後にバットを中央に置いている
  - cut_07 の包丁の刃先がにんじんに届いていない
  - 猫の手の下の影がやや大きい
- パレット外の色: 水色（#CFE8F3・#CDE7F0・#D1D7DC）を材料カード・水流・ざる・ボウルの水で使用。品質チェックで扱いを決める。
- 作らなかった素材: CU-47（ふた）→ C-POT_lid_top/45 で代用、CU-50（つまみ）→ C-BG-STOVE-45_knob_on/off で代用。追加した素材: CU-56（ざる）、CU-57（俯瞰の炎の輪）、CU-12_pot。
- 効果音: C-SE-02（炒めるジュー）は RMS −32.5 dBFS と小さいので、組み立てで音量を上げて合わせる。
- BGM: 最後の4小節は 72〜75 小節目（2:50.4〜3:00.0）。映像組織が3本の基準として確定済み。ピーク −4.48 dBFS・RMS −20.01 dBFS。
- 字幕: 29枚。cut_27 は絵コンテの分け方を優先（`make_subtitles.py` が動き列の指定を読む）。
- ルール: 作業はすべて Sonnet サブエージェント、Opus は指示・レビュー・報告のみ。外部取得ゼロ（フォントは環境の IPAゴシック `/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf` のみ）。有料生成なし。push・PR はユーザー本人の確認が必要。
- 初期に Opus が自分で作ったファイル（台本 v2・v2.1 の初版、`storyboard/_tools/rough.py` の初版）がある。
- 報告先: 映像組織 `session_01UrjLZGVPaDHKbx7ZPdFxxx`、統括 `session_01UrjLZHKCB2VqemADunsbig`。
