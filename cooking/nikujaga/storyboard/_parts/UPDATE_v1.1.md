# 変更指示（映像組織の確定事項 → 絵コンテ規約 v1.1）※全担当共通
写真（自撮影・実写）は使わないことに確定しました。絵はすべて「Microsoft Fluent Emoji の 3D 画像（MIT License）＋ PIL 自作の図形」でスライドとして作ります。

## スライドの画づくりの型（3本共通）
- 背景は無地のクリーム色（#FFF8EC）。Fluent Emoji の 3D 画像を主役に置き、まな板・鍋・皿・落としぶた・矢印・火加減アイコンなどは PIL の図形で描き足す。
- 調理の動きは拡大縮小・移動・早送りの表現で見せる（実写の手元は無い。手・菜箸・おたまは PIL の図形、または該当 Emoji）。
- ラフ画（cut_XX.png）は規約どおり白背景・グレー線のままでよい。描き直しは不要。ただし構図列・動き列・素材の説明から「写真」「自撮影」「実写」をなくし、何の Emoji をどこに置き、何を PIL で描くかに書き換える。

## 素材一覧の表（8列に変更）
| 素材ID | 種類 | 内容 | 使うカット | 作り方 | 出典URL | ライセンス | 備考 |
- 絵の素材は、使う Fluent Emoji の名前と URL まで書く。PIL で描き足す部分は 作り方=「PIL 自作」、出典URL=「—」、ライセンス=「自作」。
- 1つの素材ID＝1枚のスライド絵（Emoji 数点＋PIL 図形の合成）でよい。内容欄に使う Emoji 名を列挙し、出典URL欄に各 URL を「<br>」区切りで書く。
- ライセンス欄: Fluent Emoji は「MIT（Fluent Emoji © Microsoft Corporation）」。
- 曲は 4-1 担当だけが「C-BGM-NJ（共通BGM仕様の肉じゃが用アレンジ）｜曲｜Karplus-Strong のギター風メロディ＋ベース、温かく、180秒｜全カット｜Python 音源（numpy 合成、seed 2026）｜—｜自作｜素材づくり段階で作成」の行を入れる（旧 C-BGM 行は置き換え）。
- 4-7 担当: C-ENDCARD の備考に「下端にクレジット『Fluent Emoji © Microsoft Corporation (MIT License)』『Font: M PLUS Rounded 1c (SIL OFL 1.1)』（映像組織が組み込む）」と書く。
- 有料生成は使わない。写真がどうしても必要と思う箇所があれば、使わずに備考へ理由を書く。

## 取得確認済みの Fluent Emoji（ディレクターが HTTP 200 を確認済み。これ以外は使わない）
URL の形: https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/<名前(空白は%20)>/3D/<小文字_アンダースコア>_3d.png
| 名前 | URL |
| Potato | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Potato/3D/potato_3d.png |
| Onion | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Onion/3D/onion_3d.png |
| Carrot | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Carrot/3D/carrot_3d.png |
| Cut of meat | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Cut%20of%20meat/3D/cut_of_meat_3d.png |
| Pot of food | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Pot%20of%20food/3D/pot_of_food_3d.png |
| Cooking（フライパン） | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Cooking/3D/cooking_3d.png |
| Spoon | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Spoon/3D/spoon_3d.png |
| Kitchen knife | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Kitchen%20knife/3D/kitchen_knife_3d.png |
| Steaming bowl | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Steaming%20bowl/3D/steaming_bowl_3d.png |
| Bowl with spoon | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Bowl%20with%20spoon/3D/bowl_with_spoon_3d.png |
| Chopsticks | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Chopsticks/3D/chopsticks_3d.png |
| Fire | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Fire/3D/fire_3d.png |
| Hourglass not done | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Hourglass%20not%20done/3D/hourglass_not_done_3d.png |
| Timer clock | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Timer%20clock/3D/timer_clock_3d.png |
| Fast-forward button | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Fast-forward%20button/3D/fast-forward_button_3d.png |
| Droplet | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Droplet/3D/droplet_3d.png |
| Salt | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Salt/3D/salt_3d.png |
| Sake | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Sake/3D/sake_3d.png |
| Gloves | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Gloves/3D/gloves_3d.png |
| Light bulb | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Light%20bulb/3D/light_bulb_3d.png |
| Check mark button | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Check%20mark%20button/3D/check_mark_button_3d.png |
| Spaghetti（しらたきの代用は不可。使うなら備考で要確認） | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Spaghetti/3D/spaghetti_3d.png |
| Bubbles（煮立ち） | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Bubbles/3D/bubbles_3d.png |
| Teacup without handle | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Teacup%20without%20handle/3D/teacup_without_handle_3d.png |
| Warning | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Warning/3D/warning_3d.png |
| Wood（まな板の質感参考） | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Wood/3D/wood_3d.png |
| Clockwise vertical arrows | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Clockwise%20vertical%20arrows/3D/clockwise_vertical_arrows_3d.png |
| Dashing away（動きの表現） | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Dashing%20away/3D/dashing_away_3d.png |
| Sparkles | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Sparkles/3D/sparkles_3d.png |
| Honey pot（みりん等の代用は不可） | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Honey%20pot/3D/honey_pot_3d.png |
| Bottle with popping cork | https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/Bottle%20with%20popping%20cork/3D/bottle_with_popping_cork_3d.png |
- 該当する Emoji が無いもの（しらたき・しょうゆ・みりん・砂糖・だし・落としぶた・まな板・鍋・猫の手・竹串・ミトン以外の手・コンロのつまみ等）は PIL 自作の図形と文字ラベルで描く。Sake は「酒」に使ってよい。Gloves は「ミトン」の代用として使ってよい（備考に「ミトンの代用」）。

## 追加の統一ルール（ディレクター）
- 字幕（SRT・テロップ文）は全体で1つの素材「NJ-90 字幕」としてディレクターが入れる。各区分の素材一覧に字幕の行は入れない（すでにあれば削除）。
- 効果音は C-SE-xx を使う場所として書くだけにする（NJ 番号の効果音は作らない。既にあれば C-SE-xx に置き換え、内容欄に「◯◯の音」と書く）。番号は C-SE-01 炒める音／C-SE-02 煮える音・湯の沸く音／C-SE-03 早送り音／C-SE-04 注ぐ音 に固定。
- ラフ画は描き直さない。md の文言（構図・動き・素材ID・素材一覧）だけ直す。素材IDの範囲は前回と同じ。
- 直したら、_parts/<区分>.md と _parts/<区分>_materials.md だけを上書きし、変更点を短く報告する。
