#!/usr/bin/env python3
"""台本の表（CSV）から、テロップ表示用の一覧と SRT 字幕を作る。

標準ライブラリのみで動く（外部パッケージ・API キー・有料サービス不要）。

入力 CSV の列（1行目が見出し。列の順番は自由）:
    番号, 開始, 終了, 秒数, テロップ, ナレーション

    - 開始 / 終了 : 秒（例 12.5）, 分:秒（例 00:12.500）, 時:分:秒,ミリ秒（例 00:00:12,500）のどれでも可
    - 終了 が空なら 開始 + 秒数 で終了時刻を求める（秒数 は 例 3.0 のような秒）
    - テロップ / ナレーション は空欄可。改行は「\\n」と書くと改行になる

出力（--outdir に作成）:
    telop.csv    テロップの表示時間一覧（編集ソフトへの貼り付け用）
    subtitle.srt SRT 字幕（既定はナレーションから作成。--srt-from telop でテロップから作成）
    report.txt   チェック結果（警告・エラー）

使い方:
    python3 make_telop_srt.py samples/script_sample.csv --outdir out
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

REQUIRED_COLUMNS = ["開始"]
OPTIONAL_COLUMNS = ["番号", "終了", "秒数", "テロップ", "ナレーション"]
SENTENCE_BREAKS = "、。，．,.!?！？ 　"


@dataclass
class Row:
    line_no: int          # 入力ファイル上の行番号（報告用）
    no: str
    start: float
    end: float
    telop: str
    narration: str


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


# ---------- 時刻の変換 ----------

_TIME_RE = re.compile(r"^\s*(?:(\d+):)?(?:(\d+):)?(\d+(?:[.,]\d+)?)\s*$")


def parse_seconds(value: str) -> float:
    """「12.5」「00:12.5」「00:00:12,500」などを秒（float）にする。"""
    m = _TIME_RE.match(value)
    if not m:
        raise ValueError(f"時刻として読めません: {value!r}")
    h, mi, s = m.group(1), m.group(2), m.group(3).replace(",", ".")
    if h is not None and mi is None:
        # 「分:秒」として扱う（例 00:12.5 → 0時0分12.5秒ではなく 0分12.5秒）
        return int(h) * 60 + float(s)
    total = float(s)
    if mi is not None:
        total += int(mi) * 60
    if h is not None:
        total += int(h) * 3600
    return total


def format_srt_time(seconds: float) -> str:
    """秒 → SRT の時刻 hh:mm:ss,mmm"""
    ms_total = round(seconds * 1000)
    h, rem = divmod(ms_total, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def format_sec(seconds: float) -> str:
    return f"{seconds:.3f}"


# ---------- 文字の整形 ----------

def normalize_text(text: str) -> str:
    """セル内の「\\n」を改行にし、前後の空白を消す。"""
    return text.replace("\\n", "\n").strip()


def wrap_lines(text: str, width: int) -> list[str]:
    """1行 width 文字を目安に折り返す。できるだけ句読点や空白の後で切る。"""
    lines: list[str] = []
    for paragraph in text.split("\n"):
        s = paragraph.strip()
        while len(s) > width:
            window = s[: width + 1]
            cut = None
            for i in range(width, 0, -1):
                if window[i - 1] in SENTENCE_BREAKS:
                    cut = i
                    break
            if cut is None:
                cut = width
            lines.append(s[:cut].rstrip())
            s = s[cut:].lstrip()
        if s:
            lines.append(s)
    return lines


def count_speech_chars(text: str) -> int:
    """読み上げ速度の計算用に、空白と句読点を除いた文字数を数える。"""
    return len(re.sub(r"[\s、。，．,.!?！？「」『』（）()]", "", text))


# ---------- 読み込み ----------

def read_rows_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp932"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    raise ValueError("文字コードを判定できません（UTF-8 か Shift_JIS で保存してください）")


def load_script(path: Path, report: Report) -> list[Row]:
    import io

    text = read_rows_text(path)
    reader = csv.DictReader(io.StringIO(text))
    headers = [h.strip() for h in (reader.fieldnames or [])]
    missing = [c for c in REQUIRED_COLUMNS if c not in headers]
    if missing:
        raise ValueError(f"必須の列がありません: {', '.join(missing)}")
    if "終了" not in headers and "秒数" not in headers:
        raise ValueError("「終了」か「秒数」のどちらかの列が必要です")

    rows: list[Row] = []
    for raw in reader:
        line_no = reader.line_num
        cells = {(k or "").strip(): (v or "").strip() for k, v in raw.items()}
        if not any(cells.values()):
            continue  # 空行は無視

        try:
            start = parse_seconds(cells.get("開始", ""))
        except ValueError as e:
            report.error(f"{line_no}行目: 開始 {e}")
            continue

        end_raw = cells.get("終了", "")
        dur_raw = cells.get("秒数", "")
        try:
            if end_raw:
                end = parse_seconds(end_raw)
            elif dur_raw:
                end = start + float(dur_raw)
            else:
                report.error(f"{line_no}行目: 終了も秒数もありません")
                continue
        except ValueError as e:
            report.error(f"{line_no}行目: 終了/秒数 {e}")
            continue

        if end <= start:
            report.error(f"{line_no}行目: 終了（{end:.3f}）が開始（{start:.3f}）以前です")
            continue

        telop = normalize_text(cells.get("テロップ", ""))
        narration = normalize_text(cells.get("ナレーション", ""))
        if not telop and not narration:
            report.warn(f"{line_no}行目: テロップもナレーションも空欄です")

        rows.append(Row(line_no, cells.get("番号", "") or str(len(rows) + 1),
                        start, end, telop, narration))

    rows.sort(key=lambda r: r.start)
    return rows


# ---------- チェック ----------

def check_rows(rows: list[Row], report: Report, max_cps: float, max_chars: int, max_lines: int, text_kind: str) -> None:
    for prev, cur in zip(rows, rows[1:]):
        if cur.start < prev.end:
            report.warn(
                f"{cur.line_no}行目: 前の行（{prev.line_no}行目）と時間が重なっています"
                f"（{prev.end:.3f} > {cur.start:.3f}）"
            )
    for r in rows:
        body = r.narration if text_kind == "narration" else r.telop
        if not body:
            continue
        dur = r.end - r.start
        chars = count_speech_chars(body)
        if dur > 0 and chars / dur > max_cps:
            report.warn(
                f"{r.line_no}行目: 文字が多すぎます（{chars}文字 / {dur:.1f}秒 ＝ "
                f"{chars / dur:.1f}文字/秒。目安 {max_cps}以下）"
            )
        lines = wrap_lines(body, max_chars)
        if len(lines) > max_lines:
            report.warn(f"{r.line_no}行目: {len(lines)}行になります（目安 {max_lines}行以内）。短くしてください")


# ---------- 出力 ----------

def write_telop_csv(rows: list[Row], path: Path) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["番号", "開始", "終了", "テロップ"])
        for r in rows:
            if r.telop:
                w.writerow([r.no, format_sec(r.start), format_sec(r.end), r.telop.replace("\n", "\\n")])


def build_srt(rows: list[Row], source: str, max_chars: int, max_lines: int) -> str:
    blocks: list[str] = []
    index = 0
    for r in rows:
        body = r.narration if source == "narration" else r.telop
        if not body:
            continue
        index += 1
        lines = wrap_lines(body, max_chars)[: max_lines if max_lines > 0 else None]
        blocks.append(
            f"{index}\n{format_srt_time(r.start)} --> {format_srt_time(r.end)}\n" + "\n".join(lines) + "\n"
        )
    return "\n".join(blocks)


ASS_FILENAME = "telop_subtitle.ass"
BURNED_FILENAME = "burned.mp4"


def _ass_time(seconds: float) -> str:
    """秒 → ASS の時刻 h:mm:ss.cc（センチ秒）"""
    cs_total = round(seconds * 100)
    h, rem = divmod(cs_total, 360_000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _ass_escape(text: str) -> str:
    # ASS の制御記号を無効化し、改行は \N にする
    return text.replace("{", "(").replace("}", ")").replace("\n", "\\N")


def build_ass(rows: list[Row], max_chars: int, max_lines: int, font: str,
              width: int = 1920, height: int = 1080) -> str:
    """テロップ（上部・大きい見出し）と字幕（下部・縁取り）を別スタイル・別レイヤーで書く。

    - Telop スタイル: 画面上部中央、大きめ、Layer 1（前面）
    - Subtitle スタイル: 画面下部中央、1行 max_chars 字目安・最大 max_lines 行、黒縁取り、Layer 0
    """
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Telop,{font},{round(height * 0.085)},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,6,0,8,80,80,60,1
Style: Subtitle,{font},{round(height * 0.05)},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,4,1,2,120,120,70,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events: list[str] = []
    for r in rows:
        if r.telop:
            events.append(
                f"Dialogue: 1,{_ass_time(r.start)},{_ass_time(r.end)},Telop,,0,0,0,,"
                f"{_ass_escape(r.telop)}"
            )
        if r.narration:
            lines = wrap_lines(r.narration, max_chars)[: max_lines if max_lines > 0 else None]
            events.append(
                f"Dialogue: 0,{_ass_time(r.start)},{_ass_time(r.end)},Subtitle,,0,0,0,,"
                f"{_ass_escape(chr(10).join(lines))}"
            )
    return header + "\n".join(events) + "\n"


def burn_subtitles(video: Path, outdir: Path, ass_name: str = ASS_FILENAME,
                   out_name: str = BURNED_FILENAME) -> Path:
    """ffmpeg（ローカル・無料）で ASS を動画に焼き込む。ass.フィルタの場所指定を避けるため outdir を作業フォルダにする。"""
    import shutil
    import subprocess

    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg が見つかりません（焼き込みには ffmpeg が必要です）")
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(video.resolve()),
        "-vf", f"ass={ass_name}",
        "-c:a", "copy",
        out_name,
    ]
    subprocess.run(cmd, cwd=outdir, check=True)
    return outdir / out_name


def run(input_path: Path, outdir: Path, srt_from: str, max_chars: int, max_lines: int, max_cps: float,
        video: Path | None = None, font: str = "Noto Sans CJK JP") -> Report:
    report = Report()
    rows = load_script(input_path, report)
    if report.errors:
        return report
    check_rows(rows, report, max_cps, max_chars, max_lines, srt_from)

    outdir.mkdir(parents=True, exist_ok=True)
    write_telop_csv(rows, outdir / "telop.csv")
    srt = build_srt(rows, srt_from, max_chars, max_lines)
    (outdir / "subtitle.srt").write_text(srt, encoding="utf-8", newline="\n")
    (outdir / ASS_FILENAME).write_text(build_ass(rows, max_chars, max_lines, font),
                                       encoding="utf-8", newline="\n")
    if video is not None:
        try:
            burn_subtitles(video, outdir)
        except (RuntimeError, OSError) as e:
            report.warn(f"焼き込みに失敗: {e}")
        except Exception as e:  # subprocess.CalledProcessError など
            report.warn(f"焼き込みに失敗（ffmpeg の終了コード）: {e}")

    lines = [f"入力: {input_path.name}", f"行数: {len(rows)}", f"字幕の元: {srt_from}", ""]
    lines.append("エラー: なし" if not report.errors else "エラー:")
    lines += [f"  - {e}" for e in report.errors]
    lines.append("")
    lines.append("警告: なし" if not report.warnings else "警告（確認してください）:")
    lines += [f"  - {w}" for w in report.warnings]
    (outdir / "report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="台本CSVからテロップ一覧とSRT字幕を作る")
    p.add_argument("input", type=Path, help="台本の CSV")
    p.add_argument("--outdir", type=Path, default=Path("out"), help="出力フォルダ（既定: out）")
    p.add_argument("--srt-from", choices=["narration", "telop"], default="narration",
                   help="SRT の元にする列（既定: ナレーション）")
    p.add_argument("--max-chars", type=int, default=20, help="1行の目安文字数（既定 20）")
    p.add_argument("--max-lines", type=int, default=2, help="字幕の最大行数（既定 2）")
    p.add_argument("--max-cps", type=float, default=8.0, help="読み上げの目安 文字/秒（既定 8.0）")
    p.add_argument("--video", type=Path, default=None,
                   help="指定すると、字幕（下部・縁取り）とテロップ（上部）を焼き込んだ動画 burned.mp4 も作る（ffmpeg 必要）")
    p.add_argument("--font", default="Noto Sans CJK JP",
                   help="焼き込みに使うフォント名（既定 Noto Sans CJK JP。無ければ別の日本語フォントに変更）")
    p.add_argument("--strict", action="store_true", help="警告があれば終了コード 1 を返す")
    args = p.parse_args(argv)

    try:
        report = run(args.input, args.outdir, args.srt_from, args.max_chars, args.max_lines, args.max_cps,
                     video=args.video, font=args.font)
    except (OSError, ValueError) as e:
        print(f"エラー: {e}", file=sys.stderr)
        return 2

    if report.errors:
        print("エラーがあるため出力しませんでした。report を確認してください。", file=sys.stderr)
        for e in report.errors:
            print(f"  - {e}", file=sys.stderr)
        return 2
    print(f"出力しました: {args.outdir}（telop.csv / subtitle.srt / telop_subtitle.ass / report.txt）")
    for w in report.warnings:
        print(f"  警告: {w}")
    if report.warnings and args.strict:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
