# 品質・統合（メンバー5）

台本（JSON）から MP4 を作る統合パイプラインと、そのテストです。
設計の詳細は [DESIGN.md](DESIGN.md) を見てください。

## 中身

```
開発組織/pipeline/
  README.md              このファイル（使い方）
  DESIGN.md              統合設計（台本の形式・契約・テスト計画）
  build.py               台本の検証（check）と MP4 書き出し（build）
  tts.py                 ナレーション読み上げ（pyopenjtalk が入っているときだけ動く）
  test_build.py          テスト
  vendor/                メンバー1〜3のツール（送られてきたまま。詳細は vendor/README.md）
  examples/              動作確認用の台本とデモ素材
  .gitignore             out/ などを Git の対象外にする
```

## 必要なもの

- Python 3（標準ライブラリのみ。追加インストールは不要）
- ffmpeg / ffprobe（無料・ローカル実行）

## 使い方

このフォルダ（pipeline/）で実行します。

```bash
# 台本の検証（問題があれば場所と内容を表示）
python3 build.py check examples/script.example.json

# 台本から MP4 を書き出し
python3 build.py build examples/script.example.json -o out/example.mp4

# テスト（ffmpeg が必要）
python3 -m unittest -v test_build.py
```

### 最小版の動き（台本 1 本 → MP4）

`build` 1 コマンドで、次をまとめて行います。

1. 図（figure の PNG）を中央に重ね、0.5 秒かけてフェードイン（最小の「動く図」）
2. 字幕（subtitle）を画面下部に焼き込む
3. MP4 を書き出し、同じ名前の `.srt` も出す

字幕フォントは **Noto Sans JP**（SIL Open Font License 1.1・商用利用可）が既定です。
フォントは本リポジトリに同梱していません。使う環境で各自インストールしてください。

- インストール例（Debian/Ubuntu）：`sudo apt-get install fonts-noto-cjk`（Noto CJK 系。Noto Sans JP を含む）
- 別のフォントを使うときは環境変数で指定：`MINATO_SUBTITLE_FONT="フォント名" python3 build.py build ...`
- フォントが無い場合、ffmpeg（libass）は別のフォントで代用し、日本語が崩れることがあります。

ライセンス表記：Noto Sans JP / Noto CJK は SIL Open Font License 1.1 です。
（IPAGothic はテスト時の表示確認にだけ使い、同梱はしていません。）

## 台本の書き方（最小例）

```json
{
  "format_version": "0.3",
  "scenes": [
    { "id": "s01-title", "duration": 2.0, "telop": "タイトル", "subtitle": "" },
    { "id": "s02-body",  "duration": 3.0, "subtitle": "本文の字幕", "audio": "assets/audio/voice01.wav", "figure": "assets/figure/chart01.png" }
  ]
}
```

- `id` は英小文字・数字・`-`・`_`。重複不可。
- `duration` は秒。
- `video` / `figure` / `audio` は台本フォルダからの相対パス。省略か null なら使わない。
- 項目の意味は DESIGN.md §2 を参照。

### 統合で入ったもの（v0.3）

- **html シーン**（メンバー1）：HTML の画面を 1920x1080 で撮って、そのシーンの映像にする。動く図・アニメーションはここで作る。
  - 必要：node と Playwright（環境変数 `PLAYWRIGHT_MODULE` に Playwright の場所を指定）。Chromium はその環境のものを使う。
  - html と video は同じシーンに同時に指定できない。
- **テロップ・字幕**（メンバー2）：テロップ（上部・大見出し）と字幕（下部・縁取り）を ASS にして、最後にまとめて焼き込む。
  - 台本の `subtitle` は下部の字幕、`telop` は上部の見出しになる。
- SRT は、台本の `subtitle` から従来どおり出る。
- **図テンプレート**（メンバー3）：`chart` に HTML テンプレート（比較表・数字カード・フロー図・棒グラフ）を指定すると、そのシーンの映像になる。動きはテンプレートが持つ（長さはテンプレートの DURATION）。
  - 必要：node と Playwright（環境変数 `MINATO_NODE_PATH` に playwright の親フォルダ。export.cjs が require するため）。
  - 台本の duration とテンプレートの長さが 0.1 秒を超えて違うと警告が出る。
  - データは `data/*.js` を書き換えて差し替える（同梱はサンプル・架空値）。
  - html・chart・video は同じシーンに 2 つ以上指定できない。
- **ナレーション**（`narration`）：`audio` が無いシーンは、読み上げて音声にする（pyopenjtalk が入っている環境のみ。無ければ警告を出して無音）。
  - 読み上げは無料・ローカル（Open JTalk）。声の既定はパッケージ同梱のもの。Mei を使う場合は CC BY 3.0 のクレジット表記が必要（要確認）。
- **BGM**（台本の `bgm`、`bgm_volume` 0〜1、既定 0.15）：全体の尺にループさせ、最後の 1.5 秒をフェードアウトして、ナレーションに重ねる。BGM の音源は同梱していない。

### 未統合

- メンバー3（図）：テンプレート 4 種を統合済み（`chart`）。PNG のフェードイン（`figure`）は仮実装のまま残す。棒グラフの y 軸目盛りは端数になる（テンプレート側の仕様・要調整）。
- メンバー4（音声）：コードは未受領（調査結果の文章のみ）。統合側で pyopenjtalk による読み上げと BGM 重ねを最小版として入れた。読み上げは映像側の環境で動作確認済み（開発側では未導入）。

## 現時点の制限

- 字幕（`subtitle`）とテロップ（`telop`）は、メンバー2の ASS で焼き込む。SRT（`<出力>.srt`）も出す。
- シーン間はカットのみ（フェードなし）。
- 読み上げ（pyopenjtalk・HTS voice Mei）は、映像側の環境で動作確認済み（映像組織の theme-03）。開発側の環境では未導入のため、この repo では実行確認していない。

## 公開について

完成した MP4 は**公開前に人の OK が必要**です（CLAUDE.md）。出力先の `out/` は Git に含めません。

## ライセンス（同梱していないもの・利用者が確認するもの）

このリポジトリに含むのは、ソースコード・テスト・README のみです。以下は同梱していません。

| 対象 | 扱い | 必要な表記・確認 |
|---|---|---|
| Mei（読み上げの声、HTS Voice） | 利用者が別途入手 | CC BY 3.0。クレジット表記が必要（要確認） |
| Noto Sans JP（字幕・テロップのフォント） | 利用者が別途入手 | SIL Open Font License 1.1。商用・公開可 |
| ffmpeg | 利用者が別途インストール | ビルドにより GPL / LGPL が変わる。配布時は自分のビルドの条件を確認 |
| VOICEVOX | 使う場合のみ・利用者が別途入手 | キャラクターごとに規約が違う。利用者が規約を確認 |
| DOVA-SYNDROME（BGM） | 使う場合のみ・利用者が別途入手 | 音楽主体の配信や再配布は禁止。利用者が規約を確認 |
| Playwright / Chromium | 利用者が別途インストール | 各ライセンスに従う |

- 生成した MP4・WAV・PNG は、このリポジトリに含めない（out/ は Git の対象外）。
- 公開前に人の OK が必要（CLAUDE.md）。
