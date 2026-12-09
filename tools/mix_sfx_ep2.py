"""Mix library sound effects onto the five OVERTIME Ep.2 clips.

Usage: python mix_sfx_ep2.py     (run from comics/overtime)
Reads ep2/audio/sfx/*.mp3; rewrites ep2/reader/v<frame>.mp4 with an AAC track.
Cue format and levelling are the same as tools/mix_sfx.py:
(file, at, ss, dur, peak_db, fade_in, fade_out).
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "ep2"
SFX, OUT, TMP = ROOT / "audio" / "sfx", ROOT / "reader", ROOT / "audio" / "tmp"
TMP.mkdir(exist_ok=True)
LEN = 6.0

CUES = {
    # coil hangs glowing, bursts at ~1.8 s, three brutes land at ~4.2 s
    "1.4v": [("chargeup", 0.0, 6.3, 1.9, -9, 0.2, 0.1),
             ("eblast", 1.75, 4.85, 2.35, -2, 0.02, 0.5),
             ("zap", 1.85, 0.0, 2.0, -6, 0.0, 0.3),
             ("bodyfall", 4.1, 1.65, 1.8, -7, 0.02, 0.3)],
    # Earth shrinks, stars stretch from ~2.5 s, light tunnel from ~3.5 s
    "3.3v": [("shiphum", 0.0, 5.0, 6.0, -14, 0.4, 0.4),
             ("warp", 0.3, 3.0, 5.7, -7, 0.5, 0.5)],
    # the crowd roars the whole way; confetti bursts as the arms go up
    "4.3v": [("cheer", 0.0, 14.8, 6.0, -4, 0.3, 0.4),
             ("confetti", 1.8, 5.2, 4.2, -9, 0.02, 0.5)],
    # hologram hums; the tower lights green at ~1.0 s; mood darkens
    "6.3v": [("holo", 0.0, 10.0, 6.0, -12, 0.5, 0.4),
             ("ping", 1.0, 0.0, 1.4, -8, 0.0, 0.3),
             ("tension", 1.2, 8.0, 4.8, -7, 1.2, 0.5)],
    # rain and wind on the balcony; he turns at ~3.6 s
    "7.3v": [("rain", 0.0, 20.0, 6.0, -10, 0.3, 0.4),
             ("cape", 0.0, 3.0, 6.0, -13, 0.3, 0.4),
             ("thunder", 0.6, 0.0, 5.4, -9, 0.2, 0.6),
             ("sting", 3.3, 0.0, 2.7, -4, 0.0, 0.4)],
}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def prep(name, frame, i, ss, dur, peak_db, fi, fo):
    raw = TMP / f"{frame}_{i}_raw.wav"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur), "-i", str(SFX / f"{name}.mp3"),
         "-ac", "2", "-ar", "48000", str(raw)])
    r = run(["ffmpeg", "-i", str(raw), "-af", "volumedetect", "-f", "null", "-"])
    mx = float(re.search(r"max_volume: (-?[\d.]+) dB", r.stderr).group(1))
    out = TMP / f"{frame}_{i}.wav"
    af = [f"volume={peak_db - mx:.2f}dB"]
    if fi:
        af.append(f"afade=t=in:d={fi}")
    if fo:
        af.append(f"afade=t=out:st={max(dur - fo, 0):.2f}:d={fo}")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", ",".join(af), str(out)])
    return out


for frame, cues in CUES.items():
    ins, filt, labels = [], [], []
    for i, (name, at, ss, dur, pk, fi, fo) in enumerate(cues):
        dur = min(dur, LEN - at)
        w = prep(name, frame, i, ss, dur, pk, fi, fo)
        ins += ["-i", str(w)]
        filt.append(f"[{i + 1}:a]adelay={int(at * 1000)}:all=1[a{i}]")
        labels.append(f"[a{i}]")
    filt.append("".join(labels) + f"amix=inputs={len(cues)}:normalize=0:duration=longest,"
                f"apad=whole_dur={LEN},atrim=0:{LEN},afade=t=in:d=0.08,afade=t=out:st={LEN - 0.15}:d=0.15,"
                "alimiter=limit=0.89[mix]")
    dst = OUT / f"v{frame.replace('.', '_')}.mp4"
    src_v = TMP / f"{frame}_video.mp4"
    if not src_v.exists():  # keep the silent web encode as the picture source
        run(["ffmpeg", "-v", "error", "-y", "-i", str(dst), "-an", "-c:v", "copy", str(src_v)])
    r = run(["ffmpeg", "-v", "error", "-y", "-i", str(src_v), *ins, "-filter_complex", ";".join(filt),
             "-map", "0:v", "-map", "[mix]", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
             "-movflags", "+faststart", "-shortest", str(dst)])
    if r.returncode:
        raise SystemExit(r.stderr)
    m = run(["ffmpeg", "-i", str(dst), "-af", "volumedetect", "-vn", "-f", "null", "-"]).stderr
    print(frame, "mean", re.search(r"mean_volume: (-?[\d.]+)", m).group(1), "max", re.search(r"max_volume: (-?[\d.]+)", m).group(1))
