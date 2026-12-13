#!/usr/bin/env python3
# 本番（カレーチーム担当）  共通素材 C-SE：料理動画シリーズ共通の効果音6種
# numpy だけで合成（外部音源・サンプルなし）。乱数シード 2026 固定。
# 48kHz / 16bit / モノラル、ピーク -6 dBFS 正規化、両端フェード、9kHz 以上は抑える。
#   C-SE-01 包丁トントン 1.5s : 短いノイズバースト＋250〜350Hz 減衰サイン、0.3秒間隔×4、乾いた木の音
#   C-SE-02 炒めるジュー 2.5s : 2k〜8kHz 帯域ノイズ＋ランダムな短いクリック。立上り0.1s/終り0.4s
#   C-SE-03 ぐつぐつ 3.0s : 100〜400Hz で少しピッチ上昇する減衰サインの泡をランダム間隔で＋小さな低域ノイズ
#   C-SE-04 チャイム 1.2s : E6→C7 の2音、倍音つきサイン波の指数減衰（やさしい音）
#   C-SE-05 早送り 1.0s : 300→2000Hz の上昇スイープ＋軽いノイズ、最後は短くフェード
#   C-SE-06 注ぐ音 2.0s : 500〜3kHz 帯域ノイズを細かく振幅揺らし、高域成分をゆっくり変化
# 使い方: python3 cooking/common/C-SE.py --out-dir cooking/common/out
import argparse, os, wave
import numpy as np

SR = 48000
PEAK_DB = -6.0
rng = np.random.default_rng(2026)


def t_axis(dur):
    return np.arange(int(round(dur * SR))) / SR


def bandpass(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((f - lo) / max(lo * 0.2, 1), 0, 1) * np.clip((hi - f) / (hi * 0.2), 0, 1)
    return np.fft.irfft(X * m, len(x))


def lowpass(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / (1 + (f / fc) ** 8)
    return np.fft.irfft(X * m, len(x))


def fade(x, fin, fout):
    n = len(x)
    a, b = int(fin * SR), int(fout * SR)
    if a:
        x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b:
        x[n - b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x


def add(buf, start, sig):
    i = int(start * SR)
    j = min(len(buf), i + len(sig))
    if i < len(buf):
        buf[i:j] += sig[:j - i]


def finish(x, fin=0.01, fout=0.02):
    x = lowpass(x - np.mean(x), 9000)
    x = fade(x, fin, fout)
    return x / np.max(np.abs(x)) * 10 ** (PEAK_DB / 20)


def se01():
    n = int(1.5 * SR)
    x = np.zeros(n)
    for k, st in enumerate([0.05, 0.35, 0.65, 0.95]):
        amp = 1.0 - 0.1 * (k % 2)
        tt = t_axis(0.25)
        burst = bandpass(rng.standard_normal(len(tt)), 800, 5000) * np.exp(-tt / 0.006)
        f0 = 250 + 40 * k % 100 + 50
        body = np.sin(2 * np.pi * f0 * tt) * np.exp(-tt / 0.035)
        add(x, st, amp * (burst * 1.0 + body * 1.3))
    return finish(x, 0.005, 0.05)


def se02():
    tt = t_axis(2.5)
    noise = bandpass(rng.standard_normal(len(tt)), 2000, 8000)
    noise *= 1 + 0.25 * lowpass(rng.standard_normal(len(tt)), 30) * 8
    crk = np.zeros(len(tt))
    for s in rng.uniform(0, 2.4, 140):
        l = int(rng.uniform(0.0008, 0.003) * SR)
        c = rng.standard_normal(l) * np.exp(-np.arange(l) / (l / 4))
        add(crk, s, c * rng.uniform(0.5, 2.5))
    crk = bandpass(crk, 1500, 8500)
    x = noise / np.std(noise) + crk / np.std(crk) * 0.9
    return finish(fade(x, 0.1, 0.4), 0.1, 0.4)


def se03():
    tt = t_axis(3.0)
    x = np.zeros(len(tt))
    s = 0.02
    while s < 2.85:
        d = rng.uniform(0.05, 0.12)
        t = t_axis(d)
        f0 = rng.uniform(100, 300)
        f = f0 * (1 + 0.6 * t / d)  # ピッチが少し上がる
        ph = 2 * np.pi * np.cumsum(f) / SR
        add(x, s, np.sin(ph) * np.exp(-t / (d / 3)) * rng.uniform(0.3, 1.0))
        s += rng.exponential(0.09) + 0.015
    bg = bandpass(rng.standard_normal(len(tt)), 60, 400)
    x = x / np.max(np.abs(x)) + 0.15 * bg / np.max(np.abs(bg))
    return finish(x, 0.1, 0.3)


def se04():
    x = np.zeros(int(1.2 * SR))
    for st, f, a in [(0.02, 1318.5, 1.0), (0.22, 2093.0, 0.85)]:
        t = t_axis(1.0)
        s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.15)
             + 0.1 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.08))
        s *= np.exp(-t / 0.28) * np.minimum(t / 0.004, 1)
        add(x, st, a * s)
    return finish(x, 0.005, 0.05)


def se05():
    tt = t_axis(1.0)
    p = tt / 1.0
    f = 300 * (2000 / 300) ** p
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    n = bandpass(rng.standard_normal(len(tt)), 500, 6000)
    x = s + 0.3 * n / np.std(n)
    x *= 0.3 + 0.7 * p
    return finish(x, 0.02, 0.08)


def se06():
    tt = t_axis(2.0)
    n = bandpass(rng.standard_normal(len(tt)), 500, 3000)
    am = 1 + 0.5 * lowpass(rng.standard_normal(len(tt)), 60) * 12
    am = np.clip(am, 0.2, None)
    hi = bandpass(rng.standard_normal(len(tt)), 2500, 7000)
    hmod = 0.5 + 0.5 * np.sin(2 * np.pi * 0.6 * tt + 1.0)
    x = n / np.std(n) * am + 0.5 * hi / np.std(hi) * hmod
    return finish(fade(x, 0.15, 0.3), 0.15, 0.3)


def write(path, x):
    pcm = np.round(x * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    for i, fn in enumerate([se01, se02, se03, se04, se05, se06], 1):
        write(os.path.join(a.out_dir, f"C-SE-{i:02d}.wav"), fn())


if __name__ == "__main__":
    main()
