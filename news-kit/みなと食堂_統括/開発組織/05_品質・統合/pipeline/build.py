#!/usr/bin/env python3
"""台本(JSON) → MP4 の統合パイプライン（開発組織 メンバー5：品質・統合）。

- Python 標準ライブラリのみ使用。
- 外部依存は ffmpeg / ffprobe（ローカル実行・無料）のみ。有料 API・キーは使わない。

使い方:
  python3 build.py check examples/script.example.json
  python3 build.py build examples/script.example.json -o ../out/example.mp4

現状の対応範囲（スタブ）:
  - 台本の検証（check）
  - 映像: 台本の video（メンバー1の書き出し物）を使う。無い場合は単色カードを尺分生成
  - 音声: 台本の audio（メンバー4）を使う。無い場合は無音
  - 図: 台本の figure（メンバー3）を中央に重ねる
  - 字幕 SRT: 台本の subtitle から <出力>.srt を自動生成（シーンの開始・終了時刻つき）
  - 図: figure をフェードインさせて中央に重ねる（最小の「動く図」）
  - 字幕の焼き込み: subtitle を画面下部に焼き込む（既定 Noto Sans JP）
  - テロップ（telop）の焼き込み: 未実装（検証のみ）
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

FORMAT_VERSION = "0.2"
# 字幕フォント。既定は Noto Sans JP（SIL OFL 1.1）。環境変数 MINATO_SUBTITLE_FONT で差し替え可能
SUBTITLE_FONT = os.environ.get("MINATO_SUBTITLE_FONT", "Noto Sans JP")
SUBTITLE_SIZE = int(os.environ.get("MINATO_SUBTITLE_SIZE", "32"))
DEFAULTS = {"width": 1280, "height": 720, "fps": 30}
SCENE_ID_RE = re.compile(r"^[a-z0-9_-]+$")
TEXT_FIELDS = ("narration", "telop", "subtitle")
PATH_FIELDS = ("video", "figure", "audio")
MAX_DURATION = 600.0


class ScriptError(ValueError):
    """台本の内容が仕様に合わないとき。"""


def validate(data, base_dir):
    """台本 dict を検証し、既定値を埋めた正規化済み dict を返す。問題があれば ScriptError。"""
    errors = []
    if not isinstance(data, dict):
        raise ScriptError("トップレベルはオブジェクトである必要があります")

    if data.get("format_version") != FORMAT_VERSION:
        errors.append(f'format_version は "{FORMAT_VERSION}" にしてください')

    norm = {"format_version": FORMAT_VERSION, "title": str(data.get("title", ""))}
    for key, default in DEFAULTS.items():
        value = data.get(key, default)
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            errors.append(f"{key} は正の整数にしてください")
        norm[key] = value

    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("scenes は 1 件以上の配列にしてください")
        scenes = []

    seen = set()
    norm_scenes = []
    for index, scene in enumerate(scenes, start=1):
        label = f"scenes[{index}]"
        if not isinstance(scene, dict):
            errors.append(f"{label} はオブジェクトにしてください")
            continue

        sid = scene.get("id")
        if not isinstance(sid, str) or not SCENE_ID_RE.match(sid):
            errors.append(f"{label}.id は英小文字・数字・-・_ のみ使えます")
        elif sid in seen:
            errors.append(f"{label}.id が重複しています: {sid}")
        else:
            seen.add(sid)

        duration = scene.get("duration")
        if not isinstance(duration, (int, float)) or isinstance(duration, bool) \
                or not (0 < duration <= MAX_DURATION):
            errors.append(f"{label}.duration は 0 より大きく {MAX_DURATION:g} 秒以下の数値にしてください")

        clean = {"id": sid, "duration": float(duration) if isinstance(duration, (int, float)) else None}
        for field in TEXT_FIELDS:
            value = scene.get(field, "")
            if not isinstance(value, str):
                errors.append(f"{label}.{field} は文字列にしてください")
            clean[field] = value if isinstance(value, str) else ""

        for field in PATH_FIELDS:
            value = scene.get(field)
            if value is None:
                clean[field] = None
                continue
            if not isinstance(value, str) or os.path.isabs(value) or ".." in value.replace("\\", "/").split("/"):
                errors.append(f"{label}.{field} は台本フォルダからの相対パスにしてください")
                clean[field] = None
                continue
            full = os.path.join(base_dir, value)
            if not os.path.isfile(full):
                errors.append(f"{label}.{field} のファイルが見つかりません: {value}")
            clean[field] = full

        norm_scenes.append(clean)

    if errors:
        raise ScriptError("\n".join(errors))

    norm["scenes"] = norm_scenes
    return norm


def load_script(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return validate(data, base_dir=os.path.dirname(os.path.abspath(path)))


def _require_ffmpeg():
    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            raise RuntimeError(f"{tool} が見つかりません。ffmpeg をインストールしてください")


def _run(cmd, cwd=None):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=cwd)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg が失敗しました:\n{proc.stderr[-2000:]}")


def _render_scene(scene, cfg, out_path, workdir):
    """1 シーンを尺・解像度・fps を揃えた MP4 にする。字幕は画面下部に焼き込む。"""
    w, h, fps = cfg["width"], cfg["height"], cfg["fps"]
    dur = scene["duration"]
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]

    # 入力0: 映像（メンバー1の出力 or 単色カード）
    if scene["video"]:
        cmd += ["-stream_loop", "-1", "-i", scene["video"]]
    else:
        cmd += ["-f", "lavfi", "-t", str(dur), "-i", f"color=c=0x202020:s={w}x{h}:r={fps}"]

    # 入力1: 音声（メンバー4の出力 or 無音）
    if scene["audio"]:
        cmd += ["-i", scene["audio"]]
    else:
        cmd += ["-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo"]

    # 入力2: 図（メンバー3の出力。任意）
    has_figure = bool(scene["figure"])
    if has_figure:
        cmd += ["-loop", "1", "-i", scene["figure"]]

    base = (f"[0:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps},format=yuv420p")
    # 図: 中央に 80% 以内で重ね、0.5 秒かけてフェードインさせる（最小の「動く図」）
    if has_figure:
        max_w, max_h = int(w * 0.8), int(h * 0.8)
        filter_complex = (
            f"[2:v]scale='min({max_w},iw)':'min({max_h},ih)':force_original_aspect_ratio=decrease,"
            f"format=rgba,fade=t=in:st=0:d=0.5:alpha=1[fig];"
            f"{base}[bg];[bg][fig]overlay=(W-w)/2:(H-h)/2:shortest=1,format=yuv420p[v0]")
    else:
        filter_complex = base + "[v0]"

    # 字幕: 画面下部に焼き込む（subtitle が空なら何もしない）。SRT は作業フォルダの sub.srt を読む
    subtitle = scene.get("subtitle", "").strip()
    if subtitle:
        srt_name = "sub.srt"
        with open(os.path.join(workdir, srt_name), "w", encoding="utf-8") as f:
            f.write(f"1\n{_srt_time(0)} --> {_srt_time(dur)}\n{subtitle}\n")
        filter_complex += (f";[v0]subtitles=filename={srt_name}:force_style='"
                           f"FontName={SUBTITLE_FONT},FontSize={SUBTITLE_SIZE},Alignment=2,"
                           f"MarginV={int(h * 0.06)},Outline=2,Shadow=0'[v]")
    else:
        filter_complex += ";[v0]null[v]"

    filter_complex += ";[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[a]"

    cmd += ["-filter_complex", filter_complex, "-map", "[v]", "-map", "[a]",
            "-t", str(dur),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            out_path]
    _run(cmd, cwd=workdir)


def _srt_time(seconds):
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def write_srt(script, srt_path):
    """各シーンの subtitle を時刻つき SRT に書き出す。subtitle が空のシーンは飛ばす。"""
    lines, index, start = [], 0, 0.0
    for scene in script["scenes"]:
        end = start + scene["duration"]
        text = scene["subtitle"].strip()
        if text:
            index += 1
            lines += [str(index), f"{_srt_time(start)} --> {_srt_time(end)}", text, ""]
        start = end
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return srt_path


def build(script, out_path):
    """正規化済み台本から MP4 を作る。"""
    _require_ffmpeg()
    out_dir = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(out_dir, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for i, scene in enumerate(script["scenes"]):
            part = os.path.join(tmp, f"part{i:03d}.mp4")
            _render_scene(scene, script, part, workdir=tmp)
            parts.append(part)

        list_path = os.path.join(tmp, "list.txt")
        with open(list_path, "w", encoding="utf-8") as f:
            for part in parts:
                escaped = part.replace("'", "'\\''")
                f.write(f"file '{escaped}'\n")

        _run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
              "-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", out_path])
    write_srt(script, os.path.splitext(out_path)[0] + ".srt")
    return out_path


def probe_duration(path):
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    return float(proc.stdout.strip())


def main(argv=None):
    parser = argparse.ArgumentParser(description="台本(JSON) → MP4 統合パイプライン")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="台本を検証する")
    p_check.add_argument("script")

    p_build = sub.add_parser("build", help="台本から MP4 を作る")
    p_build.add_argument("script")
    p_build.add_argument("-o", "--output", required=True, help="出力 MP4 のパス")

    args = parser.parse_args(argv)
    try:
        script = load_script(args.script)
    except ScriptError as e:
        print("台本エラー:\n" + str(e), file=sys.stderr)
        return 2
    except (OSError, json.JSONDecodeError) as e:
        print(f"台本を読めません: {e}", file=sys.stderr)
        return 2

    if args.command == "check":
        total = sum(s["duration"] for s in script["scenes"])
        print(f"OK: {len(script['scenes'])} シーン / 合計 {total:.1f} 秒")
        return 0

    try:
        build(script, args.output)
    except RuntimeError as e:
        print(str(e), file=sys.stderr)
        return 1
    print(f"書き出し完了: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
