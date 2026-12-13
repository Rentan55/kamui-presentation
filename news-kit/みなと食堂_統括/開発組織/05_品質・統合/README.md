# 品質・統合（メンバー5）

台本（JSON）から MP4 を作る統合パイプラインと、そのテストです。
設計の詳細は [DESIGN.md](DESIGN.md) を見てください。

## 中身

```
05_品質・統合/
  README.md              このファイル（使い方）
  DESIGN.md              統合設計（台本の形式・契約・テスト計画）
  pipeline/
    build.py             台本の検証（check）と MP4 書き出し（build）
    test_build.py        テスト
  examples/
    script.example.json  動作確認用の台本（素材なし・単色カードのみ）
```

## 必要なもの

- Python 3（標準ライブラリのみ。追加インストールは不要）
- ffmpeg / ffprobe（無料・ローカル実行）

## 使い方

`pipeline/` フォルダで実行します。

```bash
# 台本の検証（問題があれば場所と内容を表示）
python3 build.py check ../examples/script.example.json

# 台本から MP4 を書き出し
python3 build.py build ../examples/script.example.json -o ../out/example.mp4

# テスト（ffmpeg が必要）
python3 -m unittest -v test_build.py
```

## 台本の書き方（最小例）

```json
{
  "format_version": "0.2",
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

## 現時点の制限

- 字幕（`subtitle`）・テロップ（`telop`）は**焼き込みしていない**（検証と SRT 出力のみ。フォント選定待ち）。字幕は SRT（`<出力>.srt`）として自動で書き出す。
- シーン間はカットのみ（フェードなし）。
- 映像・音声・図の実物（メンバー1〜4）とは、まだ通していない。

## 公開について

完成した MP4 は**公開前に人の OK が必要**です（CLAUDE.md）。出力先の `out/` は Git に含めません。
