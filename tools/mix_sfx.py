"""Mix library sound effects onto the six silent OVERTIME clips and restore audio on the fight clip.

Usage: python mix_sfx.py     (run from comics/overtime)
Reads videos/<frame>.mp4 and audio/sfx/*.mp3; writes reader/v<frame>.mp4 with an AAC track.
Each cue: (file, at, ss, dur, peak_db, fade_in, fade_out). The used part of each sound is
peak-normalised to 0 dBFS, then set to peak_db, so levels are comparable between sounds.
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SFX, VID, OUT, TMP = ROOT / "audio" / "sfx", ROOT / "videos", ROOT / "reader", ROOT / "audio" / "tmp"
TMP.mkdir(exist_ok=True)
CLIP = ROOT / "refs" / "fight_clip_10s.mp4"
LEN = 6.0

CUES = {
    "0.2v": [("fire", 0.0, 1.0, 6.0, -20, 0.3, 0.3),
             ("growl", 0.0, 0.5, 4.6, -9, 0.3, 0.5),
             ("roar", 4.4, 0.0, 1.6, -2, 0.0, 0.2)],
    "1.4v": [("eerie", 0.0, 9.0, 6.0, -6, 0.6, 0.4),
             ("bubbles", 0.0, 5.0, 6.0, -14, 0.4, 0.4),
             ("humswell", 0.0, 0.5, 6.0, -16, 0.5, 0.4)],
    "2.4v": [("walla", 0.0, 20.0, 2.7, -12, 0.2, 0.7),
             ("bulbsparks", 1.55, 0.0, 1.0, -6, 0.0, 0.2),
             ("crackle", 1.9, 0.0, 1.2, -8, 0.0, 0.2),
             ("powerdown", 2.0, 0.2, 3.0, -5, 0.0, 0.6),
             ("darkdrone", 2.6, 6.0, 3.4, -8, 0.8, 0.4)],
    "3.3v": [("fallwhoosh", 0.75, 0.0, 2.6, -6, 0.0, 0.2),
             ("boom", 1.58, 0.0, 4.4, -2, 0.0, 0.5),
             ("carcrush", 1.6, 0.0, 2.5, -5, 0.0, 0.6),
             ("rubble", 1.8, 0.0, 4.2, -9, 0.0, 0.6),
             ("caralarm", 2.6, 0.0, 3.4, -14, 0.1, 0.4)],
    "6.2v": [("humswell", 0.0, 0.0, 4.4, -10, 0.6, 0.4),
             ("arc", 3.95, 3.6, 2.05, -3, 0.02, 0.25),
             ("crackle", 4.6, 0.0, 1.4, -8, 0.0, 0.2)],
    "9.3v": [("subrumble", 0.0, 40.0, 6.0, -10, 0.4, 0.4),
             ("fireball1", 0.0, 0.0, 2.5, -7, 0.0, 0.2),
             ("farboom", 1.1, 0.0, 4.9, -5, 0.0, 0.5),
             ("fireball2", 1.6, 0.0, 2.9, -9, 0.0, 0.2)],
}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def prep(name, frame, i, ss, dur, peak_db, fi, fo):
    """Cut, fade, and level one cue; return wav path."""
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
    print(frame, re.search(r"mean_volume: (-?[\d.]+)", m).group(1), re.search(r"max_volume: (-?[\d.]+)", m).group(1))

# fight clip: put the original audio back on the two halves
for frame, ss in (("7.4v", 0), ("8.1v", 5)):
    dst = OUT / f"v{frame.replace('.', '_')}.mp4"
    src_v = TMP / f"{frame}_video.mp4"
    if not src_v.exists():
        run(["ffmpeg", "-v", "error", "-y", "-i", str(dst), "-an", "-c:v", "copy", str(src_v)])
    r = run(["ffmpeg", "-v", "error", "-y", "-i", str(src_v), "-ss", str(ss), "-t", "5", "-i", str(CLIP),
             "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "afade=t=in:d=0.08,afade=t=out:st=4.85:d=0.15",
             "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-shortest", str(dst)])
    if r.returncode:
        raise SystemExit(r.stderr)
    m = run(["ffmpeg", "-i", str(dst), "-af", "volumedetect", "-vn", "-f", "null", "-"]).stderr
    print(frame, re.search(r"mean_volume: (-?[\d.]+)", m).group(1), re.search(r"max_volume: (-?[\d.]+)", m).group(1))
