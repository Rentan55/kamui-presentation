#!/usr/bin/env bash
# make-mp4.sh — HTML を1コマンドで 1920x1080 の MP4 にする。
#
# 使い方: make-mp4.sh <画面.html> <出力.mp4> [fps=30] [秒数]
#   秒数を省略すると、画面の window.__duration（秒）を使う。
#   連番の一時フォルダは終了時に削除する。

set -euo pipefail

HTML="${1:?使い方: make-mp4.sh <画面.html> <出力.mp4> [fps=30] [秒数]}"
OUT="${2:?出力先の .mp4 を指定してください}"
FPS="${3:-30}"
SEC="${4:-}"

HERE="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/export-frames.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

ARGS=(--html "$HTML" --out "$TMP" --fps "$FPS" --mp4 "$OUT")
if [ -n "$SEC" ]; then ARGS+=(--duration "$SEC"); fi

node "$HERE/render.mjs" "${ARGS[@]}"
