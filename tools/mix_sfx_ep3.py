"""Mix library sound effects onto the five OVERTIME Ep.3 clips.

Usage: python mix_sfx_ep3.py     (run from comics/overtime)
Reads ep3/audio/sfx/*.mp3; rewrites ep3/reader/v<frame>.mp4 with an AAC track.
Cue format and levelling are the same as tools/mix_sfx.py:
(file, at, ss, dur, peak_db, fade_in, fade_out).
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "ep3"
SFX, OUT, TMP = ROOT / "audio" / "sfx", ROOT / "reader", ROOT / "audio" / "tmp"
TMP.mkdir(exist_ok=True)
LEN = 6.0

CUES = {
    # slow tilt up the tower in the rain
    "1.1v": [("rain", 0.0, 10.0, 6.0, -9, 0.3, 0.4),
             ("heli", 0.0, 2.0, 6.0, -15, 0.5, 0.5),
             ("drone", 0.0, 11.0, 6.0, -8, 1.0, 0.4)],
    # finger flick at ~0.4 s, the minion wobbles, tips over at ~5.3 s
    "3.3v": [("gong", 0.0, 0.6, 3.6, -3, 0.0, 0.8),
             ("boing", 0.7, 0.0, 1.1, -10, 0.0, 0.2),
             ("armorfall", 5.1, 9.5, 0.9, -6, 0.02, 0.2)],
    # Kirk rises from ~1.5 s and is standing by ~3.0 s
    "5.3v": [("armor", 1.2, 7.3, 2.2, -9, 0.1, 0.3),
             ("cloth", 2.3, 0.0, 2.5, -10, 0.0, 0.4),
             ("braam", 2.7, 0.0, 3.3, -3, 0.0, 0.6)],
    # the coil flickers, then goes dark at ~1.8 s
    "6.2v": [("flicker", 0.0, 5.0, 2.0, -9, 0.1, 0.2),
             ("shutdown", 0.8, 0.0, 4.5, -4, 0.0, 0.8)],
    # the blast door closes, then the lights go out one by one (door shut at ~2.0 s, dark by ~5.0 s)
    "7.3v": [("door", 1.05, 0.0, 4.2, -3, 0.0, 0.8),
             ("switch", 4.3, 0.9, 0.35, -9, 0.0, 0.05),
             ("switch", 4.6, 0.9, 0.35, -8, 0.0, 0.05),
             ("switch", 4.9, 0.9, 0.35, -7, 0.0, 0.05)],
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
