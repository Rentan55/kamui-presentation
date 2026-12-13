#!/usr/bin/env python3
"""絵コンテ.md を解析して curry.srt と overlays.json を作る（字幕ルール v1）。
使い方: python3 make_subtitles.py   （このファイルの場所を基準に動く）
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "storyboard" / "絵コンテ.md"
MAX_LINE = 15
MAX_LINES = 2
MIN_SHOW = 2.0
PER_SEC = 4.0
ERRORS = []
NOTES = []


def tsec(s):
    m, r = s.split(":")
    return round(int(m) * 60 + float(r), 3)


def split_top(s, sep="／"):
    """「」の外にある sep で分割"""
    out, cur, depth = [], "", 0
    for ch in s:
        if ch == "「":
            depth += 1
        elif ch == "」":
            depth -= 1
        if ch == sep and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


def parse_table():
    cuts = []
    for line in SRC.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| cut_"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split(" | ")]
        name = c[0]
        m = re.match(r"(\d+:\d+(?:\.\d+)?)–(\d+:\d+(?:\.\d+)?)", c[1])
        cuts.append(dict(cut=name, start=tsec(m.group(1)), end=tsec(m.group(2)),
                         motion=c[3], telop=c[4], narr=re.sub(r"（\d+）$", "", c[5]),
                         ids=[x.strip() for x in c[6].split(",")]))
    return cuts


def pack(narr):
    """句読点で断片にし、前から詰めて枚にする。返り値: [[行, ...], ...]"""
    frags = [f for f in re.findall(r"[^、。]+[、。]?", narr.replace(" ", "").replace("　", ""))]
    frags = [f.replace("。", "") for f in frags]
    sheets, cur = [], [""]
    for f in frags:
        if len(f) > MAX_LINE:
            ERRORS.append(f"断片が15字超: {f}")
        if len(cur[-1]) + len(f) <= MAX_LINE:
            cur[-1] += f
        elif len(cur) < MAX_LINES:
            cur.append(f)
        else:
            sheets.append(cur)
            cur = [f]
    sheets.append(cur)
    return sheets


def main():
    cuts = parse_table()
    if len(cuts) != 28:
        ERRORS.append(f"カット数が28でない: {len(cuts)}")
    subs, telops, boxes, se = [], [], [], []
    title = []

    for c in cuts:
        s, e = c["start"], c["end"]
        # ---- タイトル
        if c["cut"] == "cut_01":
            t = re.search(r"「(.+?)」", c["telop"]).group(1)
            title.append(dict(start=s, end=e, text=t))
            continue_sub = False
        else:
            continue_sub = True
        # ---- 字幕
        if continue_sub:
            sheets = pack(c["narr"])
            # 動き列の「字幕は…」の指定があれば、その分け方を優先する
            m = re.search(r"字幕は[^。]*", c["motion"])
            if m:
                exp = [q.split("／") for q in re.findall(r"「(.+?)」", m.group(0))]
                exp = [[x.replace("。", "") for x in q] for q in exp]
                if "".join("".join(q) for q in exp) == "".join("".join(q) for q in sheets):
                    sheets = exp
                else:
                    ERRORS.append(f"{c['cut']}: 動き列の字幕指定とナレーションの文字が違う")
            t = s
            for i, ln in enumerate(sheets):
                n = sum(len(x) for x in ln)
                d = max(n / PER_SEC, MIN_SHOW)
                st = t
                en = e if i == len(sheets) - 1 else round(t + d, 3)
                if en - st < d - 1e-9 or en > e + 1e-9:
                    ERRORS.append(f"{c['cut']}: 字幕が秒数に収まらない（枚{i+1} {st}-{en}、必要{d}）")
                subs.append(dict(start=st, end=en, lines=ln, cut=c["cut"]))
                t = en
            # 動き列の「字幕は…」との照合
            m = re.search(r"字幕は[^。]*", c["motion"])
            if m:
                exp = [q.split("／") for q in re.findall(r"「(.+?)」", m.group(0))]
                exp = [[x.replace("。", "") for x in q] for q in exp]
                if exp != sheets:
                    NOTES.append(f"{c['cut']}: 動き列の字幕の分け方と不一致 絵コンテ={exp} 生成={sheets}")
        # ---- 数値枠・テロップ
        segs = split_top(c["telop"])
        for sg in segs:
            if sg.startswith("左上") or "左上" in sg[:3]:
                q = re.search(r"「(.+?)」", sg).group(1)
                fm = re.search(r"C-FIRE（(弱|中|強|止)）", sg)
                fire = {"弱": "weak", "中": "mid", "強": "strong", "止": "off"}[fm.group(1)] if fm else None
                boxes.append(dict(start=s, end=e, text=q, fire=fire))
            elif "字幕の上の段" in sg and c["cut"] != "cut_27":
                parts = sg.split("→")
                kind = None
                for p in parts:
                    q = re.search(r"「(.+?)」", p)
                    rest = p.replace(q.group(0), "")
                    km = re.search(r"(通常|注意|コツ)", rest)
                    if km:
                        kind = {"通常": "normal", "注意": "chui", "コツ": "kotsu"}[km.group(1)]
                    tm = re.search(r"(\d+:\d+(?:\.\d+)?)–(\d+:\d+(?:\.\d+)?)", rest)
                    ts, te = (tsec(tm.group(1)), tsec(tm.group(2))) if tm else (s, e)
                    telops.append(dict(start=ts, end=te, items=[dict(kind=kind, text=q.group(1))], cut=c["cut"]))
        if c["cut"] == "cut_27":
            texts = re.findall(r"[上中下]「(.+?)」", c["telop"])
            assert len(texts) == 3, texts
            starts = [s, round(s + 2.5, 3), round(s + 5.0, 3)]  # 2:44 / 2:46.5 / 2:49
            for i in range(3):
                telops.append(dict(start=starts[i], end=starts[i + 1] if i < 2 else e,
                                   items=[dict(kind="kotsu", text=t) for t in texts[: i + 1]], cut=c["cut"]))

    # 通しの結合（同じ内容で時刻が連続）
    merged = []
    for t in telops:
        if merged and merged[-1]["items"] == t["items"] and abs(merged[-1]["end"] - t["start"]) < 1e-9 \
                and len(t["items"]) == 1:
            merged[-1]["end"] = t["end"]
        else:
            merged.append(t)
    telops = merged

    # ---- 効果音
    for c in cuts:
        s, e = c["start"], c["end"]
        ev = []  # (time, priority, id)
        for i in c["ids"]:
            if not re.fullmatch(r"C-SE-0\d", i):
                continue
            if i == "C-SE-01":
                ev += [(s + 0.3, 1, i), (round(s + (e - s) / 2, 3), 1, i)]
            elif i == "C-SE-04":
                ks = [t["start"] for t in telops if t["cut"] == c["cut"]
                      and (t["items"][-1]["kind"] == "kotsu")]
                for k in ks:
                    ev.append((k, 0, i))
            elif i in ("C-SE-05", "C-SE-06"):
                ev.append((s, 0, i))
            else:
                ev.append((s + 0.3, 1, i))
        ev.sort(key=lambda x: (x[0], x[1]))
        last = None
        for tm, _, i in ev:
            tm = round(tm, 3)
            if last is not None and tm < last + 0.5 - 1e-9:
                tm = round(last + 0.5, 3)
            last = tm
            se.append(dict(time=tm, id=i))
    se.sort(key=lambda x: x["time"])

    for t in telops:
        t.pop("cut", None)
    for x in subs:
        x.pop("cut", None)

    ov = dict(fps=30, duration=180.0,
              cuts=[dict(cut=c["cut"], start=c["start"], end=c["end"]) for c in cuts],
              title=title, subtitles=subs, telops=telops, number_boxes=boxes, se=se)
    (HERE / "overlays.json").write_text(json.dumps(ov, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    def ts(x):
        ms = round(x * 1000)
        return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
    out = []
    for i, x in enumerate(subs, 1):
        out.append(f"{i}\n{ts(x['start'])} --> {ts(x['end'])}\n" + "\n".join(x["lines"]) + "\n")
    with open(HERE / "curry.srt", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))

    for n in NOTES:
        print("注記:", n)
    if ERRORS:
        for er in ERRORS:
            print("エラー:", er)
        sys.exit(1)
    print(f"字幕 {len(subs)} / テロップ {len(telops)} / 数値枠 {len(boxes)} / 効果音 {len(se)}")


main()
