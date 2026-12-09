"""Mix library sound effects onto the four OVERTIME Ep.4 clips.

Usage: python mix_sfx_ep4.py     (run from comics/overtime)
Reads ep4/audio/sfx/*.mp3; rewrites ep4/reader/v<frame>.mp4 with an AAC track.
Cue format and levelling are the same as tools/mix_sfx.py:
(file, at, ss, dur, peak_db, fade_in, fade_out).
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "ep4"
SFX, OUT, TMP = ROOT / "audio" / "sfx", ROOT / "reader", ROOT / "audio" / "tmp"
TMP.mkdir(exist_ok=True)
LEN = 6.0

CUES = {
    # the torch lays one clean bead
    "1.4v": [("weldhum", 0.0, 2.0, 6.0, -6, 0.2, 0.5),
             ("weldspark", 0.0, 8.5, 6.0, -6, 0.1, 0.6)],
    # the flask starts to glow; colours bloom from ~3 s
    "3.4v": [("shimmerdust", 0.4, 0.0, 5.6, -10, 0.4, 0.8),
             ("shimmer", 3.2, 0.0, 2.8, -7, 0.1, 0.6)],
    # stuck at the bottom, bar wobbling; he drives up from ~4 s
    "5.4v": [("barrattle", 0.4, 6.5, 3.6, -11, 0.2, 0.5),
             ("barrack", 5.0, 3.8, 1.0, -8, 0.02, 0.3)],
    # purple light builds and floods the corridor at ~3 s; the glass hums
    "7.4v": [("field", 0.0, 1.0, 6.0, -12, 0.5, 0.4),
             ("riser", 0.0, 7.9, 6.0, -4, 0.6, 0.5),
             ("glass", 2.4, 16.0, 3.6, -10, 0.4, 0.5)],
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
