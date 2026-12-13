#!/usr/bin/env python3
"""台本(JSON) → MP4 の統合パイプライン（開発組織 メンバー5：品質・統合）。

- Python 標準ライブラリのみ使用（各メンバーのツールも標準ライブラリのみ）。
- 外部依存は ffmpeg / ffprobe（ローカル・無料）と node + Playwright（html シーンのみ）。
  有料 API・キーは使わない。

使い方:
  python3 build.py check examples/script.example.json
  python3 build.py build examples/script.example.json -o ../out/example.mp4

統合の中身:
  - html（メンバー1の書き出し基盤 vendor/member1_export/scripts/render.mjs）:
      HTML の画面を 1920x1080 で撮って、そのシーンの映像にする（動く図・アニメーション用）
  - video: 既に用意した MP4 をそのまま使う
  - telop / subtitle（メンバー2の make_telop_srt.build_ass）:
      テロップ（上部・大見出し）と字幕（下部・縁取り）を ASS にして、最後にまとめて焼き込む
  - figure（メンバー3の動く図の代わり）: PNG を中央に重ねてフェードイン（仮実装）
  - audio（メンバー4の代わり）: WAV を使う。無ければ無音（音声生成は未統合）
  - SRT: subtitle から <出力>.srt を出す
"""
import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR_TELOP = os.path.join(HERE, "vendor", "member2_telop")
VENDOR_RENDER = os.path.join(HERE, "vendor", "member1_export", "scripts", "render.mjs")
VENDOR_CHART_EXPORT = os.path.join(HERE, "vendor", "member3_charts", "export", "export.cjs")
sys.path.insert(0, VENDOR_TELOP)
import make_telop_srt as telop  # noqa: E402  (メンバー2のツール)
import tts  # noqa: E402  (ナレーション音声。pyopenjtalk があるときだけ動く)

FORMAT_VERSION = "0.3"
# 字幕・テロップのフォント。既定は Noto Sans JP（SIL OFL 1.1）。環境変数で差し替え可能
SUBTITLE_FONT = os.environ.get("MINATO_SUBTITLE_FONT", "Noto Sans JP")
DEFAULTS = {"width": 1280, "height": 720, "fps": 30}
SCENE_ID_RE = re.compile(r"^[a-z0-9_-]+$")
TEXT_FIELDS = ("narration", "telop", "subtitle")  # narration は読み上げ原稿（音声が無いとき TTS に使う）
PATH_FIELDS = ("html", "chart", "video", "figure", "audio")
MAX_DURATION = 600.0


class ScriptError(ValueError):
    """台本の内容が仕様に合わないとき。"""


BGM_VOLUME_DEFAULT = 0.15


def validate(data, base_dir):
    """台本 dict を検証し、既定値を埋めた正規化済み dict を返す。問題があれば ScriptError。"""
    errors = []
    if not isinstance(data, dict):
        raise ScriptError("トップレベルはオブジェクトである必要があります")

    if data.get("format_version") != FORMAT_VERSION:
        errors.append(f'format_version は "{FORMAT_VERSION}" にしてください')

    norm = {"format_version": FORMAT_VERSION, "title": str(data.get("title", ""))}
    bgm_vol = data.get("bgm_volume", BGM_VOLUME_DEFAULT)
    if not isinstance(bgm_vol, (int, float)) or isinstance(bgm_vol, bool) or not (0 <= bgm_vol <= 1):
        errors.append("bgm_volume は 0 から 1 の数値にしてください")
    norm["bgm_volume"] = float(bgm_vol) if isinstance(bgm_vol, (int, float)) else BGM_VOLUME_DEFAULT
    norm["bgm"] = None
    if data.get("bgm") is not None:
        bgm = data["bgm"]
        if not isinstance(bgm, str) or os.path.isabs(bgm) or ".." in bgm.replace("\\", "/").split("/"):
            errors.append("bgm は台本フォルダからの相対パスにしてください")
        elif not os.path.isfile(os.path.join(base_dir, bgm)):
            errors.append(f"bgm のファイルが見つかりません: {bgm}")
        else:
            norm["bgm"] = os.path.join(base_dir, bgm)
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

        given = [f for f in ("html", "chart", "video") if clean.get(f)]
        if len(given) > 1:
            errors.append(f"{label}: html・chart・video は同時に 2 つ以上指定できません（{', '.join(given)}）")

        norm_scenes.append(clean)

    if errors:
        raise ScriptError("\n".join(errors))

    norm["scenes"] = norm_scenes
    return norm


def load_script(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return validate(data, base_dir=os.path.dirname(os.path.abspath(path)))


def _require_tools(*tools):
    for tool in tools:
        if shutil.which(tool) is None:
            raise RuntimeError(f"{tool} が見つかりません。インストールしてください")


def _run(cmd, cwd=None):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=cwd)
    if proc.returncode != 0:
        raise RuntimeError(f"{os.path.basename(cmd[0])} が失敗しました:\n{proc.stderr[-2000:]}")


def _render_html(scene, cfg, out_mp4, workdir):
    """html シーン: メンバー1の render.mjs で画面を撮って MP4（1920x1080）にする。"""
    _require_tools("node")
    frames = os.path.join(workdir, f"frames_{scene['id']}")
    _run(["node", VENDOR_RENDER, "--html", scene["html"], "--out", frames,
          "--fps", str(cfg["fps"]), "--duration", str(scene["duration"]), "--mp4", out_mp4])


def _render_chart(scene, cfg, out_mp4, workdir):
    """chart シーン: メンバー3のテンプレート（window.render(t)）を書き出し、そのシーンの映像にする。
    テンプレートの長さ（DURATION）と台本の duration が違うと、警告を出す。"""
    _require_tools("node")
    out_dir = os.path.join(workdir, f"chart_{scene['id']}")
    env = dict(os.environ)
    if os.environ.get("MINATO_NODE_PATH"):
        env["NODE_PATH"] = os.environ["MINATO_NODE_PATH"]  # export.cjs は require('playwright') を使う
    proc = subprocess.run(["node", VENDOR_CHART_EXPORT, scene["chart"], "--out", out_dir,
                           "--fps", str(cfg["fps"])],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
    if proc.returncode != 0:
        raise RuntimeError(f"チャート書き出しに失敗しました（{scene['id']}）:\n{proc.stderr[-2000:]}")
    src = os.path.join(out_dir, "video.mp4")
    tpl = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "default=noprint_wrappers=1:nokey=1", src],
                               stdout=subprocess.PIPE, text=True, check=True).stdout.strip())
    if abs(tpl - scene["duration"]) > 0.1:
        print(f"警告: {scene['id']}: テンプレートの長さ {tpl:.2f} 秒と台本の duration {scene['duration']} 秒が違います", file=sys.stderr)
    shutil.copyfile(src, out_mp4)


def _narration_audio(scene, workdir):
    """台本の narration を読み上げて WAV にする（audio 指定があればそれを優先）。読み上げできなければ None。"""
    if scene["audio"] or not scene["narration"].strip():
        return scene["audio"]
    wav = os.path.join(workdir, f"narr_{scene['id']}.wav")
    try:
        return tts.synthesize(scene["narration"], wav)
    except tts.TTSUnavailable as e:
        print(f"警告: {scene['id']}: {e}。このシーンは無音になります", file=sys.stderr)
        return None


def _render_scene(scene, cfg, out_path, workdir):
    """1 シーンを尺・解像度・fps を揃えた MP4 にする（字幕は後段でまとめて焼き込む）。
    映像の出どころは html（メンバー1）・chart（メンバー3）・video（既成）・無ければ単色カード。"""
    w, h, fps = cfg["width"], cfg["height"], cfg["fps"]
    dur = scene["duration"]
    scene = dict(scene, audio=_narration_audio(scene, workdir))

    # html があれば先にメンバー1の撮影で映像を作り、それを映像入力として使う
    video_src = scene["video"]
    if scene["html"]:
        video_src = os.path.join(workdir, f"html_{scene['id']}.mp4")
        _render_html(scene, cfg, video_src, workdir)
    elif scene["chart"]:
        video_src = os.path.join(workdir, f"chart_{scene['id']}.mp4")
        _render_chart(scene, cfg, video_src, workdir)

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]

    # 入力0: 映像（html の撮影 / video / 単色カード）
    if video_src:
        cmd += ["-stream_loop", "-1", "-i", video_src]
    else:
        cmd += ["-f", "lavfi", "-t", str(dur), "-i", f"color=c=0x202020:s={w}x{h}:r={fps}"]

    # 入力1: 音声（メンバー4の代わり：WAV or 無音）
    if scene["audio"]:
        cmd += ["-i", scene["audio"]]
    else:
        cmd += ["-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo"]

    # 入力2: 図（メンバー3の代わり：PNG。任意）
    has_figure = bool(scene["figure"])
    if has_figure:
        cmd += ["-loop", "1", "-i", scene["figure"]]

    base = (f"[0:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps},format=yuv420p")
    # 図: 中央に 80% 以内で重ね、0.5 秒かけてフェードイン
    if has_figure:
        max_w, max_h = int(w * 0.8), int(h * 0.8)
        filter_complex = (
            f"[2:v]scale='min({max_w},iw)':'min({max_h},ih)':force_original_aspect_ratio=decrease,"
            f"format=rgba,fade=t=in:st=0:d=0.5:alpha=1[fig];"
            f"{base}[bg];[bg][fig]overlay=(W-w)/2:(H-h)/2:shortest=1,format=yuv420p[v]")
    else:
        filter_complex = base + "[v]"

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


def _telop_rows(script):
    """台本のシーンを、メンバー2のツールが読む行（開始・終了・テロップ・字幕）に変換する。"""
    rows, start = [], 0.0
    for i, scene in enumerate(script["scenes"], start=1):
        end = start + scene["duration"]
        telop_text = scene["telop"].strip()
        subtitle = scene["subtitle"].strip()
        if telop_text or subtitle:
            # メンバー2の ASS は「ナレーション」列を下部字幕に使うので、台本の subtitle をそこへ入れる
            rows.append(telop.Row(i, scene["id"], start, end, telop_text, subtitle))
        start = end
    return rows


def _burn_telop_and_subtitles(script, concat_mp4, out_path, tmp):
    """メンバー2の ASS を作って最終 MP4 に焼き込む。字幕もテロップも無ければそのままコピー。"""
    rows = _telop_rows(script)
    if not rows:
        shutil.copyfile(concat_mp4, out_path)
        return
    _require_tools("ffmpeg")
    ass_text = telop.build_ass(rows, max_chars=20, max_lines=2, font=SUBTITLE_FONT,
                               width=script["width"], height=script["height"])
    with open(os.path.join(tmp, telop.ASS_FILENAME), "w", encoding="utf-8", newline="\n") as f:
        f.write(ass_text)
    burned = telop.burn_subtitles(pathlib.Path(concat_mp4), pathlib.Path(tmp))
    shutil.move(str(burned), out_path)


def _mix_bgm(video_in, bgm, volume, total, out_path, workdir):
    """BGM を全体の尺に合わせてループ・フェードアウトし、映像の音声に重ねる（音声はそのまま重ねる）。"""
    _require_tools("ffmpeg")
    fade_st = max(0.0, total - 1.5)
    fc = (f"[1:a]atrim=0:{total},asetpts=PTS-STARTPTS,volume={volume},"
          f"afade=t=out:st={fade_st}:d=1.5[bg];"
          f"[0:a][bg]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]")
    _run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
          "-i", video_in, "-stream_loop", "-1", "-i", bgm,
          "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
          "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", out_path], cwd=workdir)


def build(script, out_path):
    """正規化済み台本から MP4 を作る（テロップ・字幕は最後に焼き込み、SRT も出す）。"""
    _require_tools("ffmpeg", "ffprobe")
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

        concat_mp4 = os.path.join(tmp, "concat.mp4")
        _run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
              "-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", concat_mp4])
        burned = os.path.join(tmp, "burned_stage.mp4")
        _burn_telop_and_subtitles(script, concat_mp4, burned, tmp)
        if script["bgm"]:
            total = sum(s["duration"] for s in script["scenes"])
            _mix_bgm(burned, script["bgm"], script["bgm_volume"], total, out_path, tmp)
        else:
            shutil.copyfile(burned, out_path)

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
    except subprocess.CalledProcessError as e:
        print(f"外部ツールが失敗しました: {e}", file=sys.stderr)
        return 1
    print(f"書き出し完了: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
