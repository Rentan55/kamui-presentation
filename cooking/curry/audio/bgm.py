#!/usr/bin/env python3
"""カレー動画「3分でわかる 基本のカレー」BGM 生成（共通BGM仕様 v1 / numpy 合成）

使い方:
    python3 cooking/curry/audio/bgm.py --out cooking/curry/audio/bgm_curry.wav [--info bgm_info.txt]

共通BGM仕様 v1（3本共通・ここは変えない）
  - 180.0 秒 / WAV 48kHz 16bit ステレオ。最初 0.5 秒フェードイン、最後 2 秒フェードアウト
  - 100 BPM・4/4（1小節 2.4 秒・全 75 小節）・ハ長調。小節 n の開始は (n-1)*2.4 秒
  - 共通モチーフ 4 小節（MOTIF / MOTIF_CHORDS）。3 本で必ず同じ旋律
  - 構成: イントロ 4 小節（モチーフ）→ 本体（8 小節単位、8 小節に 1 回モチーフを薄く）
          → 72 小節目からの 4 小節でモチーフを全体で鳴らし C で終える
  - 音色は numpy 合成（Karplus-Strong ギター風 / 倍音サイン波の鍵盤・鉄琴風 / ノイズのシェイカー /
    サイン波スイープのキック）。歌・声なし。乱数シード 2026 固定。外部音源・サンプルなし
  - ナレーションなし（字幕のみ）なのでダッキングなし。全編一定の控えめな音量
    ピーク <= -3 dBFS、全体 RMS -20 dBFS 前後。高域を抑え、クリップさせない

カレーのアレンジ（このファイルの「ARRANGEMENT」節だけ差し替えれば他の 2 本にも使える）
  - ギター風（KS）のメロディ＋伴奏（偶数 8 小節単位=アルペジオ、奇数=ストローク）
  - シェイカー（8 分）とやわらかいキック（1・3 拍）で少しリズミカルに（キックは 3 小節目から）
  - ベースは低いサイン波で根音（3 拍目は 5 度）。仕上げに鉄琴風のモチーフ（本体は薄く、終盤は全体で）
  - 本体の和声は C-G-Am-F の繰り返し。モチーフの小節ではモチーフ指定のコード（C-G-F-G/C）を使う
"""
import argparse
import math
import time
import wave

import numpy as np

# =====================================================================
# 共通仕様 v1（定数）
# =====================================================================
SR = 48000
DURATION = 180.0
BPM = 100
BEAT = 60.0 / BPM            # 0.6 s
BAR = BEAT * 4               # 2.4 s
EIGHTH = BEAT / 2
N_BARS = 75
FADE_IN = 0.5
FADE_OUT = 2.0
SEED = 2026
TARGET_RMS_DB = -20.0
PEAK_CEIL_DB = -3.0

NOTE_BASE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(name):
    """'E4' -> 64"""
    return 12 * (int(name[-1]) + 1) + NOTE_BASE[name[0]]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# 共通モチーフ（音名, 拍数）。4 小節。小節ごとのコード（コード名, 拍数）
MOTIF = [
    [("E4", 1), ("G4", 1), ("A4", 1), ("G4", 1)],
    [("E4", 1), ("D4", 0.5), ("C4", 0.5), ("D4", 2)],
    [("E4", 1), ("G4", 1), ("A4", 1), ("C5", 1)],
    [("B4", 1), ("G4", 1), ("C5", 2)],
]
MOTIF_CHORDS = [[("C", 4)], [("G", 4)], [("F", 4)], [("G", 2), ("C", 2)]]
BASIC_PROGRESSION = ["C", "G", "Am", "F"]

# 構成（小節は 1 始まり）
INTRO_BARS = (1, 4)
BODY_UNIT = 8
BODY_FIRST = 5
BODY_MOTIF_STARTS = list(range(5, 69, 8))   # 5,13,...,61（4 小節で 8 小節単位の頭に薄く）
TAIL_BARS = (69, 71)                        # 本体の最後の 3 小節（つなぎ）
TAIL_CHORDS = ["Am", "F", "G"]
FINALE_START = 72                           # 72〜75 小節でモチーフを全体で鳴らす

# コードのボイシング（MIDI）。bass = 根音
VOICINGS = {
    "C":  dict(bass=36, notes=[48, 52, 55, 60, 64]),
    "G":  dict(bass=43, notes=[43, 47, 50, 55, 59]),
    "Am": dict(bass=45, notes=[45, 52, 57, 60, 64]),
    "F":  dict(bass=41, notes=[41, 48, 53, 57, 60]),
}

# =====================================================================
# ARRANGEMENT（カレー）: ここから下のパラメータ／build_events を差し替える
# =====================================================================
# 種別ごとの音量（正規化前の相対値）とパン（-1 左 〜 +1 右）
LEVEL = dict(melody=1.2, arp=0.36, strum=0.28, bass=0.25, bell=0.20, keys=0.12,
             kick=0.50, shaker=0.35)
PAN = dict(melody=0.25, arp=-0.30, strum=-0.30, bass=0.0, bell=0.45, keys=-0.10,
           kick=0.0, shaker=0.30)
KS_T60 = dict(melody=1.8, arp=1.2, strum=1.0)   # Karplus-Strong の減衰（秒, 基音で -60dB）
ARP_PATTERN = [0, 2, 3, 4, 3, 2, 3, 4]          # 8 分ごとに鳴らすボイシングの番号
STRUM_PATTERN = {0: "D", 2: "D", 3: "U", 5: "U", 6: "D", 7: "U"}   # 8 分位置: 下げ/上げ
STRUM_SPREAD = 0.011                            # 弦ごとのずれ（秒）
KICK_FROM_BAR = 3


def bar_chord_plan():
    """各小節のコード進行 [(chord, start_beat, beats)]（1 始まり、長さ 75）"""
    plan = {}
    for bar in range(1, N_BARS + 1):
        if INTRO_BARS[0] <= bar <= INTRO_BARS[1]:
            plan[bar] = MOTIF_CHORDS[bar - 1]
        elif FINALE_START <= bar:
            plan[bar] = MOTIF_CHORDS[bar - FINALE_START]
        elif TAIL_BARS[0] <= bar <= TAIL_BARS[1]:
            plan[bar] = [(TAIL_CHORDS[bar - TAIL_BARS[0]], 4)]
        else:
            pos = (bar - BODY_FIRST) % BODY_UNIT
            if pos < 4:
                plan[bar] = MOTIF_CHORDS[pos]
            else:
                plan[bar] = [(BASIC_PROGRESSION[pos - 4], 4)]
    out = {}
    for bar, lst in plan.items():
        t = 0
        seq = []
        for name, beats in lst:
            seq.append((name, t, beats))
            t += beats
        out[bar] = seq
    return out


def chord_at(plan, bar, beat):
    for name, st, ln in plan[bar]:
        if st <= beat < st + ln:
            return name
    return plan[bar][-1][0]


def bar_start(bar):
    return (bar - 1) * BAR


def build_events(rng):
    """イベント列を作る。(t, kind, midi, dur, vel)。kind は LEVEL のキー"""
    ev = []
    plan = bar_chord_plan()
    motif_log = []

    def add(t, kind, m, dur, vel=1.0):
        ev.append((t, kind, m, dur, vel))

    def add_motif(start_bar, vel, kind="melody", octave=0, log=False):
        for i, bar_notes in enumerate(MOTIF):
            beat = 0.0
            for name, beats in bar_notes:
                t = bar_start(start_bar + i) + beat * BEAT
                m = midi(name) + octave
                add(t, kind, m, beats * BEAT * 0.96, vel)
                if log:
                    motif_log.append((t, start_bar + i, beat + 1, name, hz(m), beats * BEAT))
                beat += beats

    # --- メロディ ---
    add_motif(1, 1.0, log=True)                                  # イントロ
    for b in BODY_MOTIF_STARTS:
        add_motif(b, 0.45)                                        # 本体は薄く
    add_motif(FINALE_START, 0.65)                                # 終盤は全体で
    add_motif(FINALE_START, 0.5, kind="bell", octave=12)

    # --- 小節ごとの伴奏・リズム ---
    for bar in range(1, N_BARS + 1):
        t0 = bar_start(bar)
        finale = bar >= FINALE_START
        if bar <= INTRO_BARS[1]:
            style = "arp"
        elif bar >= TAIL_BARS[0]:
            style = "strum"
        else:
            style = "arp" if ((bar - BODY_FIRST) // BODY_UNIT) % 2 == 0 else "strum"
        last = bar == N_BARS

        # シェイカー（8 分）。最終小節は 3 拍目の手前まで
        for i in range(8):
            if last and i >= 4:
                break
            add(t0 + i * EIGHTH, "shaker", 0, 0.1, 0.55 if i % 2 == 0 else 0.9)
        # キック（1・3 拍）
        if bar >= KICK_FROM_BAR:
            add(t0, "kick", 0, 0.3, 1.0)
            if not last:
                add(t0 + 2 * BEAT, "kick", 0, 0.3, 0.9)

        # ベース（1 拍目＝根音、3 拍目＝5 度）
        for beat, five in ((0, False), (2, True)):
            v = VOICINGS[chord_at(plan, bar, beat)]
            m = v["bass"] + (7 if five else 0)
            add(t0 + beat * BEAT, "bass", m, 2 * BEAT if not last else 3.0, 1.0 if not five else 0.8)
        if last:
            pass

        # コード楽器
        if last:
            # 最終小節: 1 拍目 G / 3 拍目 C を大きく鳴らして C で終える
            for beat in (0, 2):
                v = VOICINGS[chord_at(plan, bar, beat)]
                add_strum(ev, t0 + beat * BEAT, v["notes"], "D", 2.5 if beat else 1.2, 1.0, rng)
        elif style == "arp":
            for i in range(8):
                v = VOICINGS[chord_at(plan, bar, i / 2)]
                n = v["notes"][ARP_PATTERN[i]]
                add(t0 + i * EIGHTH + rng.uniform(-0.003, 0.003), "arp", n, 1.0, 1.0 if i % 2 == 0 else 0.8)
        else:
            for i, d in STRUM_PATTERN.items():
                v = VOICINGS[chord_at(plan, bar, i / 2)]
                add_strum(ev, t0 + i * EIGHTH + rng.uniform(-0.003, 0.003), v["notes"], d,
                          0.55, 1.0 if d == "D" else 0.65, rng)

        # 終盤は鍵盤の和音で厚みを足す
        if finale:
            for beat in (0, 2):
                if last and beat == 0:
                    pass
                name = chord_at(plan, bar, beat)
                ln = 2 * BEAT * 0.98 if not (last and beat == 2) else 3.0
                for m in VOICINGS[name]["notes"][1:4]:
                    add(t0 + beat * BEAT, "keys", m + 12, ln, 0.45)
    return ev, motif_log


def add_strum(ev, t, notes, direction, dur, vel, rng):
    order = list(notes) if direction == "D" else list(notes[1:])[::-1]
    for k, m in enumerate(order):
        ev.append((t + k * STRUM_SPREAD, "strum", m, dur, vel * (1.0 - 0.04 * k)))


# =====================================================================
# 音色合成
# =====================================================================
class Synth:
    def __init__(self, rng):
        self.rng = rng
        self.cache = {}

    # --- Karplus-Strong（ブロック単位でベクトル化）---
    def ks(self, m, t60, length):
        key = ("ks", m, t60)
        if key in self.cache:
            return self.cache[key]
        f = hz(m)
        n = int(round(SR / f - 0.5))              # 平均フィルタの遅延 0.5 サンプル込み
        f_act = SR / (n + 0.5)
        ratio = f / f_act
        raw_len = int(math.ceil(length * SR * ratio)) + 4
        blocks = int(math.ceil(raw_len / n))
        d = 10 ** (-3.0 / (t60 * SR / (n + 0.5)))   # 1 周回あたりの減衰
        g = 0.5 * d
        y = np.zeros((blocks + 1) * n + 2)
        burst = self.rng.uniform(-1, 1, n)
        burst = np.convolve(burst, [0.25, 0.5, 0.25], mode="same")    # 高域を丸める
        burst -= burst.mean()
        y[1:n + 1] = burst
        for k in range(1, blocks):
            s = k * n + 1
            y[s:s + n] = g * (y[s - n:s] + y[s - n - 1:s - 1])
        raw = y[1:1 + blocks * n]
        pos = np.arange(int(length * SR)) * ratio
        pos = pos[pos < len(raw) - 1]
        w = np.interp(pos, np.arange(len(raw)), raw)
        # 立ち上がりを整えて 1 次ローパス気味に（鋭い高域を避ける）
        w = w * np.minimum(1.0, np.arange(len(w)) / (0.002 * SR))
        w = 0.5 * (w + np.concatenate(([0.0], w[:-1])))
        w /= np.max(np.abs(w)) + 1e-9
        self.cache[key] = w
        return w

    # --- 倍音つきサイン波（鍵盤・鉄琴・ベース）---
    def tone(self, kind, m, length):
        key = (kind, m)
        if key in self.cache:
            return self.cache[key]
        t = np.arange(int(length * SR)) / SR
        f = hz(m)
        if kind == "bass":
            parts = [(1.0, 1.0, 0.9), (2.0, 0.30, 0.5), (3.0, 0.10, 0.3)]
            att = 0.010
        elif kind == "bell":
            parts = [(1.0, 1.0, 0.9), (2.0, 0.35, 0.5), (3.0, 0.15, 0.3), (4.2, 0.08, 0.15)]
            att = 0.003
        else:  # keys（やわらかい和音）
            parts = [(1.0, 1.0, 1.2), (2.0, 0.25, 0.7), (3.0, 0.08, 0.4)]
            att = 0.025
        w = np.zeros_like(t)
        for mult, amp, tau in parts:
            if f * mult < 9000:
                w += amp * np.sin(2 * np.pi * f * mult * t) * np.exp(-t / tau)
        w *= np.minimum(1.0, t / att)
        w /= np.max(np.abs(w)) + 1e-9
        self.cache[key] = w
        return w

    def kick(self):
        if "kick" not in self.cache:
            t = np.arange(int(0.4 * SR)) / SR
            fr = 45 + 85 * np.exp(-t / 0.035)
            ph = 2 * np.pi * np.cumsum(fr) / SR
            w = np.sin(ph) * np.exp(-t / 0.10) * np.minimum(1.0, t / 0.003)
            self.cache["kick"] = w / np.max(np.abs(w))
        return self.cache["kick"]

    def shaker(self, accent):
        key = ("shk", accent)
        if key not in self.cache:
            n = int((0.09 if accent else 0.06) * SR)
            t = np.arange(n) / SR
            x = self.rng.uniform(-1, 1, n + 1)
            x = np.diff(x)                                   # 高域寄りのノイズ
            x = np.convolve(x, [1, 2, 3, 4, 3, 2, 1], mode="same") / 16.0   # 高域を丸める（4 kHz 付近から下げる）
            env = np.exp(-t / (0.022 if accent else 0.012)) * np.minimum(1.0, t / 0.004)
            w = x * env
            self.cache[key] = w / np.max(np.abs(w))
        return self.cache[key]


def place(L, R, t, wave_, gain, pan, dur=None):
    i0 = max(0, int(round(t * SR)))
    if i0 >= len(L):
        return
    w = wave_
    if dur is not None:
        n = int((dur + 0.04) * SR)
        if n < len(w):
            w = w[:n].copy()
            r = int(0.04 * SR)
            w[-r:] *= np.linspace(1, 0, r)
    n = min(len(w), len(L) - i0)
    ang = (pan + 1) * math.pi / 4
    gl, gr = math.cos(ang) * math.sqrt(2), math.sin(ang) * math.sqrt(2)
    L[i0:i0 + n] += w[:n] * (gain * gl)
    R[i0:i0 + n] += w[:n] * (gain * gr)


def render(events, rng):
    total = int(round(DURATION * SR))
    L = np.zeros(total)
    R = np.zeros(total)
    syn = Synth(rng)
    for t, kind, m, dur, vel in sorted(events, key=lambda e: e[0]):
        g = LEVEL[kind] * vel
        pan = PAN[kind]
        if kind in KS_T60:
            w = syn.ks(m, KS_T60[kind], min(3.0, KS_T60[kind] + 0.6))
            place(L, R, t, w, g, pan, dur)
        elif kind == "bass":
            place(L, R, t, syn.tone("bass", m, 2.0), g, pan, dur)
        elif kind == "bell":
            place(L, R, t, syn.tone("bell", m, 2.5), g, pan, dur if dur < 2.5 else None)
        elif kind == "keys":
            place(L, R, t, syn.tone("keys", m, 3.2), g, pan, dur)
        elif kind == "kick":
            place(L, R, t, syn.kick(), g, pan)
        elif kind == "shaker":
            place(L, R, t, syn.shaker(vel > 0.7), g, pan)
    return L, R, syn


# =====================================================================
# マスタリング
# =====================================================================
def db(x):
    return 20 * math.log10(max(x, 1e-12))


def master(L, R):
    total = len(L)
    fade = np.ones(total)
    nin = int(FADE_IN * SR)
    nout = int(FADE_OUT * SR)
    fade[:nin] = 0.5 - 0.5 * np.cos(np.pi * np.arange(nin) / nin)
    fade[-nout:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(nout) / nout)
    fade[-1] = 0.0
    ceil = 10 ** (PEAK_CEIL_DB / 20)
    th = 0.45
    for _ in range(4):
        rms = math.sqrt(np.mean((L * fade) ** 2 + (R * fade) ** 2) / 2)
        g = 10 ** (TARGET_RMS_DB / 20) / rms
        L, R = L * g, R * g
        out = []
        for x in (L, R):
            a = np.abs(x)
            over = a > th
            y = x.copy()
            y[over] = np.sign(x[over]) * (th + (ceil - th) * np.tanh((a[over] - th) / (ceil - th)))
            out.append(y)
        L, R = out
    return L * fade, R * fade


def write_wav(path, L, R):
    pcm = np.empty(len(L) * 2, dtype="<i2")
    pcm[0::2] = np.round(np.clip(L, -1, 1) * 32767)
    pcm[1::2] = np.round(np.clip(R, -1, 1) * 32767)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# =====================================================================
# 計測・確認
# =====================================================================
def fundamental(w):
    """自己相関で基音を推定（放物線補間）"""
    seg = w[int(0.02 * SR):int(0.32 * SR)]
    seg = seg - seg.mean()
    nfft = 1 << 16
    sp = np.fft.rfft(seg, nfft)
    ac = np.fft.irfft(np.abs(sp) ** 2)[:3000]
    lo = int(SR / 1500)
    # 最初の大きな極大（最大値の 0.6 倍以上）を基音周期とする
    thr = 0.6 * ac[lo:].max()
    k = lo
    while k < len(ac) - 2 and not (ac[k] >= thr and ac[k] >= ac[k - 1] and ac[k] >= ac[k + 1]):
        k += 1
    a, b, c = ac[k - 1], ac[k], ac[k + 1]
    off = 0.5 * (a - c) / (a - 2 * b + c)
    return SR / (k + off)


def measure(path, motif_log, syn):
    with wave.open(path, "rb") as w:
        ch, sw, sr, nf = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(nf)
    x = np.frombuffer(raw, dtype="<i2").reshape(-1, ch).astype(np.float64) / 32768.0
    lines = []
    dur = nf / sr
    peak = np.max(np.abs(x))
    rms = math.sqrt(np.mean(x ** 2))
    clipped = int(np.sum(np.abs(np.frombuffer(raw, dtype="<i2")) >= 32767))
    lines.append("カレー BGM 測定結果（共通BGM仕様 v1）")
    lines.append(f"ファイル: {path.split('/')[-1]}  コーデック: PCM 16bit LE")
    lines.append(f"長さ: {dur:.4f} 秒（{nf} サンプル）  サンプルレート: {sr} Hz  チャンネル: {ch}")
    lines.append(f"ピーク: {db(peak):.2f} dBFS  全体RMS: {db(rms):.2f} dBFS  クリップ(|s|>=32767)サンプル数: {clipped}")
    lL = np.sqrt(np.mean(x[:, 0] ** 2)); lR = np.sqrt(np.mean(x[:, 1] ** 2))
    lines.append(f"左RMS: {db(lL):.2f} dBFS  右RMS: {db(lR):.2f} dBFS")
    mono = x.mean(axis=1)
    sp = np.abs(np.fft.rfft(mono)) ** 2
    freqs = np.fft.rfftfreq(len(mono), 1 / sr)
    hi = sp[freqs > 8000].sum() / sp.sum()
    lines.append(f"8 kHz 以上のエネルギー比: {10 * math.log10(max(hi, 1e-15)):.1f} dB（全体比）")
    n_in = int(0.5 * sr)
    n_out = int(2.0 * sr)
    def r(a):
        return db(math.sqrt(np.mean(a ** 2)))
    lines.append(f"フェードイン: 先頭0.01秒の最大 {db(np.max(np.abs(x[:480]))):.1f} dBFS / "
                 f"0.0-0.1秒 RMS {r(x[:int(0.1*sr)]):.1f} / 0.4-0.5秒 RMS {r(x[int(0.4*sr):n_in]):.1f} / "
                 f"0.5-1.0秒 RMS {r(x[n_in:2*n_in]):.1f} dBFS（最初のサンプル値 {x[0,0]:.5f}）")
    lines.append(f"フェードアウト: 177.0-178.0秒 RMS {r(x[int(177*sr):int(178*sr)]):.1f} / "
                 f"178.0-178.5秒 {r(x[int(178*sr):int(178.5*sr)]):.1f} / 179.0-179.5秒 {r(x[int(179*sr):int(179.5*sr)]):.1f} / "
                 f"179.9-180.0秒 {r(x[int(179.9*sr):]):.1f} dBFS（最後のサンプル値 {x[-1,0]:.5f}）")
    lines.append("")
    lines.append("小節ごとの RMS（dBFS, 小節 n = (n-1)*2.4 秒〜n*2.4 秒）")
    bar_n = int(round(BAR * sr))
    vals = []
    for b in range(N_BARS):
        seg = x[b * bar_n:(b + 1) * bar_n]
        vals.append(db(math.sqrt(np.mean(seg ** 2))))
    for i in range(0, N_BARS, 5):
        lines.append("  " + "  ".join(f"{i + j + 1:2d}:{vals[i + j]:6.1f}" for j in range(5) if i + j < N_BARS))
    mid = vals[4:71]
    lines.append(f"小節RMS 最小 {min(vals):.1f}（小節 {int(np.argmin(vals)) + 1}）最大 {max(vals):.1f}（小節 {int(np.argmax(vals)) + 1}）"
                 f"  無音小節(< -60 dBFS): {sum(v < -60 for v in vals)}")
    lines.append(f"本体 5-71 小節の RMS 範囲: {min(mid):.1f} 〜 {max(mid):.1f} dBFS（小節 1 はフェードイン、75 はフェードアウトで低くなる）")
    lines.append("")
    lines.append("イントロのモチーフ（合成側データ: 開始時刻・小節/拍・音名・目標周波数。実測は KS 波形の FFT 基音）")
    for t, bar, beat, name, f, d in motif_log:
        meas = fundamental(syn.ks(round(69 + 12 * math.log2(f / 440)), KS_T60["melody"], min(3.0, KS_T60["melody"] + 0.6)))
        cents = 1200 * math.log2(meas / f)
        lines.append(f"  {t:6.2f}s  小節{bar} 拍{beat:g}  {name:<3s} 目標 {f:7.2f} Hz  実測 {meas:7.2f} Hz ({cents:+.1f} cent)  長さ {d:.2f}s")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--info", default=None, help="測定結果テキスト（既定: --out と同じディレクトリの bgm_info.txt）")
    a = ap.parse_args()
    t_start = time.time()
    rng = np.random.default_rng(SEED)
    events, motif_log = build_events(rng)
    L, R, syn = render(events, rng)
    L, R = master(L, R)
    write_wav(a.out, L, R)
    info_path = a.info or (a.out.rsplit("/", 1)[0] + "/bgm_info.txt" if "/" in a.out else "bgm_info.txt")
    text = measure(a.out, motif_log, syn)
    with open(info_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    print(f"events={len(events)} elapsed={time.time() - t_start:.1f}s")


if __name__ == "__main__":
    main()
