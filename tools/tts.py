#!/usr/bin/env python3
"""Generate the narration with a natural male voice (Kokoro, offline).

Usage: python3 tools/tts.py episodes/2026-12-14 [--voice am_michael] [--speed 0.85]
Reads script.txt (sections start with a line "@section_id").
Writes narration.mp3 (mono, 64 kbps) and segments.json (one entry per sentence,
with start/end time, text, paragraph and section) for the text-follows-voice player.
Takes about as long as the audio itself on a normal laptop CPU.
"""
import sys, re, json, argparse, pathlib, subprocess
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

ROOT = pathlib.Path(__file__).resolve().parent.parent
SR = 24000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--voice", default="am_michael")
    ap.add_argument("--speed", type=float, default=0.85)
    a = ap.parse_args()
    d = pathlib.Path(a.episode)
    k = Kokoro(str(ROOT / "models" / "kokoro-v1.0.onnx"), str(ROOT / "models" / "voices-v1.0.bin"))

    # pronunciation fixes: global file + optional per-episode file
    rep = json.loads((ROOT / "tools" / "pronunciation.json").read_text())
    if (d / "pronunciation.json").exists():
        rep.update(json.loads((d / "pronunciation.json").read_text()))

    parts = re.split(r"^@(\w+)\n", (d / "script.txt").read_text(), flags=re.M)[1:]
    out, segs, t, pi = [], [], 0.0, 0

    def sil(s):
        nonlocal t
        out.append(np.zeros(int(SR * s), dtype=np.float32)); t += s

    sil(0.6)
    for si in range(0, len(parts), 2):
        sec = parts[si]
        paras = [p for p in parts[si + 1].strip().split("\n\n") if p.strip()]
        for p in paras:
            for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", p.strip().replace("\n", " ")):
                spoken = s
                for x, y in rep.items():
                    spoken = re.sub(r"\b" + re.escape(x) + r"\b", y, spoken)
                audio, _ = k.create(spoken, voice=a.voice, speed=a.speed, lang="en-us")
                audio = audio.astype(np.float32)
                nz = np.where(np.abs(audio) > 0.01)[0]
                if len(nz):
                    audio = audio[max(0, nz[0] - 480): nz[-1] + 1200]
                st = t; out.append(audio); t += len(audio) / SR
                segs.append({"s": round(st, 2), "e": round(t, 2), "t": s, "p": pi, "sec": sec})
                sil(0.55)
            pi += 1; sil(0.6)
        sil(1.2)
        print(f"{sec}: {t/60:.1f} min", flush=True)

    wav = d / "narration.wav"
    sf.write(wav, np.concatenate(out), SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5",
                    "-ar", "24000", "-ac", "1", "-b:a", "64k", str(d / "narration.mp3")], check=True)
    wav.unlink()
    (d / "segments.json").write_text(json.dumps(segs, ensure_ascii=False))
    print(f"done: {t/60:.1f} min, {len(segs)} sentences")


if __name__ == "__main__":
    main()
