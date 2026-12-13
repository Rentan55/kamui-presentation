#!/usr/bin/env python3
"""統合パイプラインのテスト（標準 unittest）。

実行: python3 -m unittest -v test_build.py   （pipeline/ フォルダで実行）
ffmpeg / ffprobe が必要。
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

import build
import make_telop_srt as telop  # メンバー2のツール（vendor/member2_telop）

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLE = os.path.join(HERE, "..", "examples", "script.example.json")


def _make_asset(path, kind):
    """テスト用の素材を ffmpeg で生成する（外部素材は使わない）。"""
    if kind == "audio":
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
               "-f", "lavfi", "-i", "sine=frequency=440:duration=1", path]
    elif kind == "image":
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
               "-f", "lavfi", "-i", "color=c=red:s=200x120", "-frames:v", "1", path]
    else:  # video
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
               "-f", "lavfi", "-i", "testsrc=size=320x240:rate=30:duration=1",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", path]
    subprocess.run(cmd, check=True)


class ValidateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _script(self, **overrides):
        data = {
            "format_version": "0.3",
            "scenes": [{"id": "s01", "duration": 1.5}],
        }
        data.update(overrides)
        return data

    def test_example_is_valid(self):
        script = build.load_script(EXAMPLE)
        self.assertEqual(len(script["scenes"]), 3)
        self.assertEqual(script["width"], 1280)

    def test_defaults_are_filled(self):
        norm = build.validate(self._script(), self.tmp)
        self.assertEqual((norm["width"], norm["height"], norm["fps"]), (1280, 720, 30))
        self.assertEqual(norm["scenes"][0]["telop"], "")
        self.assertIsNone(norm["scenes"][0]["audio"])

    def test_srt_timing_and_skip_empty(self):
        scenes = [{"id": "a", "duration": 2.0, "subtitle": "一行目"},
                  {"id": "b", "duration": 1.5, "subtitle": ""},
                  {"id": "c", "duration": 2.25, "subtitle": "三行目"}]
        script = build.validate(self._script(scenes=scenes), self.tmp)
        path = os.path.join(self.tmp, "x.srt")
        build.write_srt(script, path)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(text, "1\n00:00:00,000 --> 00:00:02,000\n一行目\n\n"
                               "2\n00:00:03,500 --> 00:00:05,750\n三行目\n")

    def test_rejects_wrong_version(self):
        with self.assertRaises(build.ScriptError):
            build.validate(self._script(format_version="9.9"), self.tmp)

    def test_rejects_duplicate_and_bad_ids(self):
        data = self._script(scenes=[{"id": "a", "duration": 1}, {"id": "a", "duration": 1},
                                    {"id": "Bad ID", "duration": 1}])
        with self.assertRaises(build.ScriptError) as ctx:
            build.validate(data, self.tmp)
        msg = str(ctx.exception)
        self.assertIn("重複", msg)
        self.assertIn("英小文字", msg)

    def test_rejects_non_positive_duration(self):
        with self.assertRaises(build.ScriptError):
            build.validate(self._script(scenes=[{"id": "s1", "duration": 0}]), self.tmp)

    def test_rejects_absolute_and_parent_paths(self):
        for bad in ("/etc/passwd", "../secret.png"):
            data = self._script(scenes=[{"id": "s1", "duration": 1, "figure": bad}])
            with self.assertRaises(build.ScriptError, msg=bad):
                build.validate(data, self.tmp)

    def test_missing_asset_file_is_reported(self):
        data = self._script(scenes=[{"id": "s1", "duration": 1, "audio": "nope.wav"}])
        with self.assertRaises(build.ScriptError) as ctx:
            build.validate(data, self.tmp)
        self.assertIn("見つかりません", str(ctx.exception))

    def test_empty_scenes_rejected(self):
        with self.assertRaises(build.ScriptError):
            build.validate(self._script(scenes=[]), self.tmp)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg が必要")
class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        _make_asset(os.path.join(self.tmp, "voice.wav"), "audio")
        _make_asset(os.path.join(self.tmp, "fig.png"), "image")
        _make_asset(os.path.join(self.tmp, "clip.mp4"), "video")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _build(self, scenes, **overrides):
        data = {"format_version": "0.3", "scenes": scenes}
        data.update(overrides)
        path = os.path.join(self.tmp, "script.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        script = build.load_script(path)
        out = os.path.join(self.tmp, "out", "result.mp4")
        build.build(script, out)
        return out

    def test_example_script_builds_with_expected_length(self):
        script = build.load_script(EXAMPLE)
        out = os.path.join(self.tmp, "example.mp4")
        build.build(script, out)
        expected = sum(s["duration"] for s in script["scenes"])
        self.assertAlmostEqual(build.probe_duration(out), expected, delta=0.2)
        self.assertTrue(os.path.isfile(os.path.splitext(out)[0] + ".srt"))

    def test_mixed_inputs_video_audio_figure(self):
        out = self._build([
            {"id": "s1", "duration": 2.0, "video": "clip.mp4", "audio": "voice.wav", "figure": "fig.png"},
            {"id": "s2", "duration": 1.0, "audio": "voice.wav"},
            {"id": "s3", "duration": 1.5, "video": "clip.mp4"},
        ])
        self.assertAlmostEqual(build.probe_duration(out), 4.5, delta=0.25)

    def test_subtitle_burn_in_and_srt_together(self):
        out = self._build([
            {"id": "s1", "duration": 1.5, "subtitle": "字幕テスト", "figure": "fig.png"},
            {"id": "s2", "duration": 1.0, "subtitle": ""},
        ])
        self.assertAlmostEqual(build.probe_duration(out), 2.5, delta=0.2)
        with open(os.path.splitext(out)[0] + ".srt", encoding="utf-8") as f:
            self.assertIn("字幕テスト", f.read())

    def test_audio_shorter_than_scene_is_padded(self):
        # voice.wav は 1 秒。シーンは 3 秒あるので無音で埋まり、全体は 3 秒になること
        out = self._build([{"id": "s1", "duration": 3.0, "audio": "voice.wav"}])
        self.assertAlmostEqual(build.probe_duration(out), 3.0, delta=0.2)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg が必要")
class AudioStageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        _make_asset(os.path.join(self.tmp, "voice.wav"), "audio")
        _make_asset(os.path.join(self.tmp, "clip.mp4"), "video")
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
                        "-i", "sine=frequency=220:duration=2", os.path.join(self.tmp, "bgm.wav")],
                       check=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _build(self, data):
        path = os.path.join(self.tmp, "script.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        out = os.path.join(self.tmp, "out", "result.mp4")
        build.build(build.load_script(path), out)
        return out

    def test_bgm_is_mixed_over_whole_timeline(self):
        out = self._build({"format_version": "0.3", "bgm": "bgm.wav", "bgm_volume": 0.3,
                           "scenes": [{"id": "s1", "duration": 3.0, "video": "clip.mp4"}]})
        self.assertAlmostEqual(build.probe_duration(out), 3.0, delta=0.2)
        proc = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a",
                               "-show_entries", "stream=codec_name", "-of", "csv=p=0", out],
                              stdout=subprocess.PIPE, text=True, check=True)
        self.assertEqual(proc.stdout.strip(), "aac")

    def test_narration_without_tts_still_builds(self):
        # pyopenjtalk が無い環境では読み上げを飛ばし、警告だけ出して無音で完成すること
        try:
            import pyopenjtalk  # noqa: F401
            self.skipTest("pyopenjtalk が入っているため、無音フォールバックは対象外")
        except ImportError:
            pass
        out = self._build({"format_version": "0.3",
                           "scenes": [{"id": "s1", "duration": 2.0, "narration": "こんにちは"}]})
        self.assertAlmostEqual(build.probe_duration(out), 2.0, delta=0.2)

    def test_bgm_volume_out_of_range_rejected(self):
        with self.assertRaises(build.ScriptError):
            build.validate({"format_version": "0.3", "bgm_volume": 2,
                            "scenes": [{"id": "s1", "duration": 1}]}, self.tmp)


class IntegrationTest(unittest.TestCase):
    """統合で増えた部分：テロップ（メンバー2 ASS）・html 検証・html 撮影（メンバー1）。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_telop_rows_map_subtitle_to_narration_column(self):
        script = build.validate({"format_version": "0.3", "scenes": [
            {"id": "a", "duration": 2.0, "telop": "見出し", "subtitle": "字幕"},
            {"id": "b", "duration": 1.0},
        ]}, self.tmp)
        rows = build._telop_rows(script)
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0].start, rows[0].end), (0.0, 2.0))
        self.assertEqual((rows[0].telop, rows[0].narration), ("見出し", "字幕"))
        ass = telop.build_ass(rows, 20, 2, "Noto Sans JP")
        self.assertIn("Telop,Noto Sans JP", ass)
        self.assertIn("Subtitle,Noto Sans JP", ass)

    def test_html_and_video_together_is_rejected(self):
        for name in ("clip.mp4", "page.html"):
            open(os.path.join(self.tmp, name), "w").close()
        data = {"format_version": "0.3", "scenes": [
            {"id": "s1", "duration": 1, "html": "page.html", "video": "clip.mp4"}]}
        with self.assertRaises(build.ScriptError) as ctx:
            build.validate(data, self.tmp)
        self.assertIn("同時に 2 つ以上", str(ctx.exception))


@unittest.skipUnless(shutil.which("ffmpeg") and os.environ.get("PLAYWRIGHT_MODULE"),
                     "ffmpeg と PLAYWRIGHT_MODULE（Playwright の場所）が必要")
class HtmlSceneTest(unittest.TestCase):
    def test_html_demo_builds_with_expected_length(self):
        tmp = tempfile.mkdtemp()
        try:
            script = build.load_script(os.path.join(HERE, "..", "examples", "script.html-demo.json"))
            out = os.path.join(tmp, "demo.mp4")
            build.build(script, out)
            expected = sum(s["duration"] for s in script["scenes"])
            self.assertAlmostEqual(build.probe_duration(out), expected, delta=0.25)
            self.assertTrue(os.path.isfile(os.path.splitext(out)[0] + ".srt"))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class ChartValidateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        for name in ("clip.mp4", "page.html", "tpl.html"):
            open(os.path.join(self.tmp, name), "w").close()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_chart_and_html_together_is_rejected(self):
        data = {"format_version": "0.3", "scenes": [
            {"id": "s1", "duration": 1, "chart": "tpl.html", "html": "page.html"}]}
        with self.assertRaises(build.ScriptError) as ctx:
            build.validate(data, self.tmp)
        self.assertIn("同時に 2 つ以上", str(ctx.exception))

    def test_chart_alone_is_accepted(self):
        data = {"format_version": "0.3", "scenes": [{"id": "s1", "duration": 1, "chart": "tpl.html"}]}
        norm = build.validate(data, self.tmp)
        self.assertTrue(norm["scenes"][0]["chart"].endswith("tpl.html"))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("node") and os.environ.get("MINATO_NODE_PATH"),
                     "ffmpeg・node と MINATO_NODE_PATH（playwright の親フォルダ）が必要")
class ChartSceneTest(unittest.TestCase):
    def test_chart_demo_builds_with_expected_length(self):
        tmp = tempfile.mkdtemp()
        try:
            script = build.load_script(os.path.join(HERE, "..", "examples", "script.chart-demo.json"))
            out = os.path.join(tmp, "chart.mp4")
            build.build(script, out)
            expected = sum(s["duration"] for s in script["scenes"])
            self.assertAlmostEqual(build.probe_duration(out), expected, delta=0.25)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
