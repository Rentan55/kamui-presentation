"""ナレーション音声（日本語読み上げ）の作成。無料・ローカル（Open JTalk / pyopenjtalk）。

- pyopenjtalk が入っている環境でだけ動く。入っていなければ TTSUnavailable を投げ、呼び出し側が警告を出す。
- 声（HTS Voice）の既定はパッケージに同梱のもの。Mei（CC BY 3.0）を使う場合はクレジット表記が必要（要確認）。
- 出力は 16bit モノラルの WAV。標準ライブラリの wave で書く。
"""
import wave


class TTSUnavailable(RuntimeError):
    """読み上げエンジンが使えないとき。"""


def synthesize(text, out_wav):
    """text を読み上げて out_wav（WAV）に書く。成功すると out_wav を返す。"""
    try:
        import pyopenjtalk  # 任意依存
    except ImportError as e:
        raise TTSUnavailable("pyopenjtalk が入っていないため、読み上げできません") from e

    samples, rate = pyopenjtalk.tts(text)  # numpy int16 配列, サンプルレート
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(rate))
        wf.writeframes(samples.tobytes())
    return out_wav
