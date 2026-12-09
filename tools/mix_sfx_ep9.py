"""Mix library sound effects onto the clips and moving panels of OVERTIME season 2 episode 4 (ep9).

Usage: python mix_sfx_ep9.py     (run from comics/overtime, after build_reader.py ep9)
Reads ep9/audio/sfx/*.mp3; rewrites ep9/reader/v<frame>.mp4 with an AAC track.
Cue format: (file, at, ss, dur, peak_db, fade_in, fade_out). Clip length is read from each file,
so 6 s clips and 4 s moving panels both work.
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "ep9"
SFX, OUT, TMP = ROOT / "audio" / "sfx", ROOT / "reader", ROOT / "audio" / "tmp"
TMP.mkdir(exist_ok=True)

CUES = {
    # big clips (6 s)
    "0.1v": [("steps", 0.0, 2.0, 6.0, -5, 0.3, 0.6)],
    "2.1v": [("powerhum", 0.0, 0.0, 6.0, -5, 0.2, 0.6)],
    "6.5v": [("charge", 0.0, 0.0, 4.2, -6, 0.2, 0.3),
             ("chains", 3.9, 0.0, 2.1, -2, 0.0, 0.6)],
    "6.9v": [("fireburst", 0.0, 0.0, 3.0, -5, 0.0, 0.5),
             ("powerup", 0.0, 2.0, 6.0, -4, 0.3, 0.6)],
    # moving panels (4 s): heard once, then the picture loops silently
    "0.3m": [("drone", 0.0, 4.0, 4.0, -8, 0.5, 0.6)],
    "1.3m": [("toast", 0.3, 0.0, 3.6, -5, 0.05, 0.5)],
    "3.3m": [("weld", 0.0, 2.0, 4.0, -6, 0.1, 0.5)],
    "3.5m": [("collapse", 0.0, 3.0, 4.0, -3, 0.2, 0.5)],
    "4.3m": [("arc", 0.0, 9.0, 4.0, -6, 0.1, 0.5)],
    "5.3m": [("cheer", 0.2, 0.0, 3.8, -5, 0.1, 0.6)],
    "5.5m": [("rain", 0.0, 5.0, 4.0, -6, 0.5, 0.6)],
    "6.3m": [("shimmer", 0.0, 2.0, 4.0, -5, 0.3, 0.5)],
    "6.6m": [("boom", 0.0, 0.0, 4.0, -1, 0.0, 0.8)],
    "6.8m": [("fire", 0.0, 3.0, 4.0, -4, 0.3, 0.6)],
}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def length(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).stdout.strip())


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
    dst = OUT / f"v{frame.replace('.', '_')}.mp4"
    src_v = TMP / f"{frame}_video.mp4"
    if not src_v.exists():  # keep the silent web encode as the picture source
        run(["ffmpeg", "-v", "error", "-y", "-i", str(dst), "-an", "-c:v", "copy", str(src_v)])
    LEN = round(length(src_v), 2)
    ins, filt, labels = [], [], []
    for i, (name, at, ss, dur, pk, fi, fo) in enumerate(cues):
        dur = min(dur, LEN - at)
        w = prep(name, frame, i, ss, dur, pk, fi, fo)
        ins += ["-i", str(w)]
        filt.append(f"[{i + 1}:a]adelay={int(at * 1000)}:all=1[a{i}]")
        labels.append(f"[a{i}]")
    filt.append("".join(labels) + f"amix=inputs={len(cues)}:normalize=0:duration=longest,"
                f"apad=whole_dur={LEN},atrim=0:{LEN},afade=t=in:d=0.08,afade=t=out:st={LEN - 0.15:.2f}:d=0.15,"
                "alimiter=limit=0.89[mix]")
    r = run(["ffmpeg", "-v", "error", "-y", "-i", str(src_v), *ins, "-filter_complex", ";".join(filt),
             "-map", "0:v", "-map", "[mix]", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
             "-movflags", "+faststart", "-shortest", str(dst)])
    if r.returncode:
        raise SystemExit(r.stderr)
    m = run(["ffmpeg", "-i", str(dst), "-af", "volumedetect", "-vn", "-f", "null", "-"]).stderr
    print(frame, LEN, "s  mean", re.search(r"mean_volume: (-?[\d.]+)", m).group(1), "max", re.search(r"max_volume: (-?[\d.]+)", m).group(1))
