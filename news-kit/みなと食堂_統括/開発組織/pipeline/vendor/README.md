# vendor（他メンバーのツールを、送られてきたそのままの形で置いたもの）

統合のため、メンバーから送られてきたソースを置いています。改変は下の一覧に明記します。

| フォルダ | 出典 | 内容 | 改変 |
|---|---|---|---|
| member1_export/ | メンバー1（書き出し基盤） | HTML 画面を 1920x1080 で撮って MP4 にする（render.mjs / encode.sh / make-mp4.sh） | render.mjs の 1 箇所のみ：`import()` の結果から `chromium` を取る行に default 経由の読み取りを追加（CJS 版 playwright 対策） |
| member2_telop/ | メンバー2（テロップ・字幕） | 台本 CSV からテロップ一覧・SRT・ASS を作り、動画に焼き込む（make_telop_srt.py） | なし |
| member3_charts/ | メンバー3（図・グラフ） | 比較表・数字カード・フロー図・棒グラフの HTML テンプレート（data/*.js で中身を決める）と書き出し（export/export.cjs） | なし（コミット e8b4089 の内容をそのまま配置） |

- メンバー2の単体テスト（24 件）は、この repo には置いていません（送付の 3 通目までで、テストは送付元で実行済み）。統合側のテストは pipeline/test_build.py にあります。
- メンバー4（音声）はコードが未受領（調査結果のみ）。音声は統合側で最小版を作った（tts.py、pipeline 直下）。
