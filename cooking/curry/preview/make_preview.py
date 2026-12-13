#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""カレー動画 途中プレビュー組み立て。実行: python3 make_preview.py [CRF]
本番カラー(art/cuts, art/trial) があればそれ、無ければ絵コンテのラフ画。時刻表は subtitles/overlays.json。"""
import glob, importlib.util, json, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CURRY = os.path.dirname(HERE)
COMMON = os.path.join(os.path.dirname(CURRY), "common")
FIRE_DIR = os.path.join(COMMON, "out")
FONT = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
OUT = os.path.join(HERE, "curry_preview.mp4")
W, H, FPS, DUR = 1280, 720, 30, 180.0
CROSS = 0.3
CREAM = (0xFF, 0xF8, 0xEC)
CRF = sys.argv[1] if len(sys.argv) > 1 else "30"

spec = importlib.util.spec_from_file_location("ctelop", os.path.join(COMMON, "C-TELOP.py"))
ct = importlib.util.module_from_spec(spec); spec.loader.exec_module(ct)
ov = json.load(open(os.path.join(CURRY, "subtitles", "overlays.json"), encoding="utf-8"))
cuts = ov["cuts"]
N = len(cuts)


def find_color(i):
    n = "cut_%02d" % i
    for pat in (n + "_1.png", n + "*.png"):
        g = sorted(glob.glob(os.path.join(CURRY, "art", "cuts", pat)))
        if g:
            return g[0]
    if i == 1:
        p = os.path.join(CURRY, "art", "trial", "cut_01_color.png")
        if os.path.exists(p):
            return p
    return None


# ---- 各カットの画（1920x1080 で保持してズーム時に縮小）
pics, is_color = [], []
for i in range(1, N + 1):
    cp = find_color(i)
    if cp:
        im = Image.open(cp).convert("RGB").resize((1920, 1080), Image.LANCZOS)
        is_color.append(True)
    else:
        im = Image.open(os.path.join(CURRY, "storyboard", "cut_%02d.png" % i)).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle([0, 380, im.width, im.height], fill=CREAM)
        d.rectangle([40, 20, 340, 100], fill=CREAM)
        im = im.resize((1920, 1080), Image.LANCZOS)
        is_color.append(False)
    pics.append(im)
NCOLOR = sum(is_color)
print("本番絵", NCOLOR, "/", N, flush=True)


def zoomed(i, t):
    c = cuts[i]
    u = min(max((t - c["start"]) / (c["end"] - c["start"]), 0), 1)
    z = 1.0 + 0.05 * u
    cw, ch = 1920 / z, 1080 / z
    x0, y0 = (1920 - cw) / 2, (1080 - ch) / 2
    return np.asarray(pics[i].resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)))


# ---- 文字レイヤー（1920x1080→1280x720）
_cache = {}
def small(layer):
    return layer.resize((W, H), Image.LANCZOS)

def overlay_for(key):
    if key in _cache:
        return _cache[key]
    ti, si, tl, nb = key
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    def put(l):
        nonlocal lay
        lay = Image.alpha_composite(lay, small(l))
    if nb is not None:
        b = ov["number_boxes"][nb]
        put(ct.number_box_layer(b["text"], b["fire"], FONT, FIRE_DIR))
    if tl is not None:
        put(ct.telop_layer(ov["telops"][tl]["items"], FONT))
    if si is not None:
        put(ct.subtitle_layer(ov["subtitles"][si]["lines"], FONT))
    if ti:
        put(ct.title_layer(ov["title"][0]["text"], FONT))
    a = np.asarray(lay).astype(np.float32)
    res = (a[..., :3] * (a[..., 3:] / 255.0), 1 - a[..., 3:] / 255.0)
    _cache[key] = res
    return res

def find(lst, t):
    for k, e in enumerate(lst):
        if e["start"] <= t < e["end"]:
            return k
    return None

# 「途中プレビュー」バッジ
badge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bd = ImageDraw.Draw(badge)
bf = ImageFont.truetype(FONT, 24)
txt = "途中プレビュー"
tw = bd.textlength(txt, font=bf)
bx1, by0 = W - 16, 14
bx0, by1 = bx1 - tw - 28, by0 + 40
bd.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=(255, 255, 255, 180))
bd.text(((bx0 + bx1) / 2, (by0 + by1) / 2), txt, font=bf, fill=(0x4A, 0x2C, 0x1A, 255), anchor="mm")
ba = np.asarray(badge).astype(np.float32)
BADGE = (ba[..., :3] * (ba[..., 3:] / 255.0), 1 - ba[..., 3:] / 255.0)

def cut_index(t):
    for k, c in enumerate(cuts):
        if c["start"] <= t < c["end"]:
            return k
    return N - 1

# ---- 音声
def read_wav(p):
    w = wave.open(p)
    ch, sr, n = w.getnchannels(), w.getframerate(), w.getnframes()
    a = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768
    a = a.reshape(-1, ch)
    if ch == 1:
        a = np.repeat(a, 2, axis=1)
    assert sr == 48000, p
    return a

NS = int(DUR * 48000)
mix = np.zeros((NS, 2), np.float32)
bgm_p = os.path.join(CURRY, "audio", "bgm_curry.wav")
HAS_BGM = os.path.exists(bgm_p)
if HAS_BGM:
    b = read_wav(bgm_p)[:NS]
    mix[:len(b)] += b
for e in ov["se"]:
    s = read_wav(os.path.join(FIRE_DIR, e["id"] + ".wav"))
    i0 = int(e["time"] * 48000)
    s = s[:max(0, NS - i0)]
    mix[i0:i0 + len(s)] += s
pk = float(np.abs(mix).max())
lim = 10 ** (-1.5 / 20)
if pk > lim:
    mix *= lim / pk
print("peak dBFS", 20 * np.log10(max(np.abs(mix).max(), 1e-9)), "BGM", HAS_BGM, flush=True)
wav = os.path.join(HERE, "_mix.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())

# ---- 映像
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
       "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a",
       "-c:v", "libx264", "-preset", "medium", "-crf", CRF, "-pix_fmt", "yuv420p", "-movflags", "+faststart",
       "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-t", "%.3f" % DUR, OUT]
pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in range(int(DUR * FPS)):
    t = f / FPS
    k = cut_index(t)
    base = zoomed(k, t).astype(np.float32)
    # 切れ目のクロスフェード（境界の前後 0.15 秒）
    if k + 1 < N and t >= cuts[k + 1]["start"] - CROSS / 2:
        a = (t - (cuts[k + 1]["start"] - CROSS / 2)) / CROSS
        base = base * (1 - a) + zoomed(k + 1, t).astype(np.float32) * a
    elif k > 0 and t < cuts[k]["start"] + CROSS / 2:
        a = (t - (cuts[k]["start"] - CROSS / 2)) / CROSS
        base = zoomed(k - 1, t).astype(np.float32) * (1 - a) + base * a
    title = (t < 4.0) and not is_color[0]
    key = (title, find(ov["subtitles"], t), find(ov["telops"], t), find(ov["number_boxes"], t))
    pre, inv = overlay_for(key)
    base = base * inv + pre
    base = base * BADGE[1] + BADGE[0]
    pr.stdin.write(np.clip(base + 0.5, 0, 255).astype(np.uint8).tobytes())
    if f % 600 == 0:
        print("frame", f, flush=True)
pr.stdin.close(); pr.wait()
os.remove(wav)
print("done", os.path.getsize(OUT) / 1e6, "MB; color", NCOLOR, "bgm", HAS_BGM)
