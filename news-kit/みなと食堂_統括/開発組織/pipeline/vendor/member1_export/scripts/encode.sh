#!/usr/bin/env bash
# encode.sh — 連番 PNG（frame_000001.png ...）を 1920x1080 の MP4 にする。
#
# 使い方: encode.sh <連番フォルダ> <fps> <出力.mp4> [libx264|libsvtav1]
#   既定の libx264 は H.264 で、ほぼすべての再生環境で再生できる。
#   libsvtav1 は AV1（ファイルは小さくなるが書き出しは遅い）。
# 環境変数 FFMPEG で ffmpeg の場所を変えられる（既定: ffmpeg）。

set -euo pipefail

FRAMES_DIR="${1:?使い方: encode.sh <連番フォルダ> <fps> <出力.mp4> [libx264|libsvtav1]}"
FPS="${2:?fps を指定してください}"
OUT="${3:?出力先の .mp4 を指定してください}"
CODEC="${4:-libx264}"
FFMPEG="${FFMPEG:-ffmpeg}"
FFPROBE="${FFPROBE:-ffprobe}"

W=1920
H=1080

if ! ls "$FRAMES_DIR"/frame_000001.png >/dev/null 2>&1; then
  echo "エラー: frame_000001.png が見つかりません: $FRAMES_DIR" >&2
  exit 1
fi

# 入力が 1920x1080 でなければ止める（歪んだ映像を作らないため）
IN_SIZE="$("$FFPROBE" -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$FRAMES_DIR/frame_000001.png")"
if [ "$IN_SIZE" != "${W}x${H}" ]; then
  echo "エラー: フレームの大きさが ${W}x${H} ではありません（$IN_SIZE）" >&2
  exit 1
fi

case "$CODEC" in
  libx264)
    ENC=(-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart) ;;
  libsvtav1)
    ENC=(-c:v libsvtav1 -preset 6 -crf 30 -pix_fmt yuv420p -movflags +faststart) ;;
  *)
    echo "エラー: 未対応のコーデック: $CODEC（libx264 か libsvtav1）" >&2
    exit 2 ;;
esac

mkdir -p "$(dirname "$OUT")"

"$FFMPEG" -hide_banner -loglevel error -y \
  -framerate "$FPS" -i "$FRAMES_DIR/frame_%06d.png" \
  -vf "scale=${W}:${H}:flags=lanczos,setsar=1" \
  -r "$FPS" \
  "${ENC[@]}" \
  "$OUT"

# 書き出し結果の確認（サイズ・比率・フレーム数）
PROBE="$("$FFPROBE" -v error -select_streams v:0 \
  -show_entries stream=width,height,codec_name,pix_fmt,avg_frame_rate,nb_frames \
  -of default=nw=1 "$OUT")"
echo "$PROBE"
GOT="$("$FFPROBE" -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$OUT")"
if [ "$GOT" != "${W}x${H}" ]; then
  echo "エラー: 出力の大きさが ${W}x${H} ではありません（$GOT）" >&2
  exit 1
fi
echo "OK: ${W}x${H}（16:9）の MP4 を書き出しました: $OUT"
