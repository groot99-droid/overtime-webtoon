"""Build the OVERTIME Ep.1 scroll reader: web-sized panels, clips, and index.html with lettering.

Usage: python build_reader.py            (run from comics/overtime)
Output: reader/index.html, reader/p*.jpg, reader/v*.mp4
Lettering lives in SETS below (mirrors LETTERING.md); edit there and rebuild.
"""
import html
import subprocess
from pathlib import Path
from PIL import Image

import sys
EP = sys.argv[1] if len(sys.argv) > 1 else "ep1"   # "ep1" (default) or "ep2", "ep3", ...
ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT if EP == "ep1" else ROOT / EP
PANELS, VIDEOS, OUT = BASE / "panels", BASE / "videos", BASE / "reader"
CLIP = ROOT / "refs" / "fight_clip_10s.mp4"
OUT.mkdir(exist_ok=True)


def fid(frame):
    return frame.replace(".", "_")


def export_panel(frame, width=1200):
    dst = OUT / f"p{fid(frame)}.jpg"
    if dst.exists():
        return dst.name
    im = Image.open(PANELS / f"{frame}.png").convert("RGB")
    bbox = Image.eval(im.convert("L"), lambda v: 255 if v > 12 else 0).getbbox()
    if bbox:
        im = im.crop(bbox)  # trim letterbox bars
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(dst, quality=80, optimize=True, progressive=True)
    return dst.name


def export_video(frame, src, ss=None, t=None):
    dst = OUT / f"v{fid(frame)}.mp4"
    poster = OUT / f"p{fid(frame)}.jpg"
    if not dst.exists():
        cmd = ["ffmpeg", "-v", "error", "-y"]
        if ss is not None:
            cmd += ["-ss", str(ss)]
        cmd += ["-i", str(src)]
        if t is not None:
            cmd += ["-t", str(t)]
        cmd += ["-an", "-vf", "scale=1280:720,setsar=1", "-c:v", "libx264", "-crf", "27", "-preset", "slow",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)]
        subprocess.run(cmd, check=True)
    if not poster.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dst), "-frames:v", "1", "-q:v", "3", str(poster)], check=True)
    return dst.name, poster.name


import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib
SETS = importlib.import_module("lettering" if EP == "ep1" else f"lettering_{EP}").SETS

e = html.escape


def letters(items):
    out = []
    for it in items:
        kind, pos, text = it[0], it[1], it[2]
        extra = (" " + it[3]) if len(it) > 3 else ""
        if kind == "chat":
            rows = "".join(f'<span class="msg"><b>{e(n)}</b>{e(t)}</span>' for n, t in text)
            out.append(f'<div class="l chat {pos}">{rows}</div>')
        else:
            out.append(f'<p class="l {kind} {pos}{extra}">{e(text)}</p>')
    return "".join(out)


def dims(name):
    with Image.open(OUT / name) as im:
        return im.width, im.height


def panel(frame, items, cls="panel"):
    name = export_panel(frame)
    w, h = dims(name)
    return (f'<figure class="{cls}"><img src="{name}" width="{w}" height="{h}" loading="lazy" decoding="async" '
            f'alt="Panel {e(frame)}">{letters(items)}</figure>')


def video(frame, items):
    if EP == "ep1" and frame == "7.4v":
        v, p = export_video(frame, CLIP, ss=0, t=5)
    elif EP == "ep1" and frame == "8.1v":
        v, p = export_video(frame, CLIP, ss=5, t=5)
    else:
        v, p = export_video(frame, VIDEOS / f"{frame}.mp4")
    return (f'<figure class="panel vid"><video src="{v}" poster="{p}" width="1280" height="720" muted loop playsinline '
            f'preload="none" aria-label="Video moment {e(frame)}"></video>'
            f'<button class="play" type="button" aria-label="Play or pause this clip"></button>{letters(items)}</figure>')


def grid(frames):
    rows, rest = [], list(frames)
    if len(rest) == 2:
        a, b = rest
        return f'<div class="row pair two">{panel(*a, cls="panel framed")}{panel(*b, cls="panel framed")}</div>'
    first = rest.pop(0)
    rows.append(f'<div class="row full">{panel(*first, cls="panel framed")}</div>')
    while rest:
        pair, rest = rest[:2], rest[2:]
        if len(pair) == 1:
            rows.append(f'<div class="row full">{panel(*pair[0], cls="panel framed")}</div>')
        else:
            rows.append('<div class="row pair">' + "".join(panel(*p, cls="panel framed") for p in pair) + "</div>")
    return "".join(rows)


body = []
for kind, payload in SETS:
    if kind == "cin":
        body.append(f'<section class="set cin">{panel(*payload[0])}</section>')
    elif kind == "vid":
        body.append(f'<section class="set cin">{video(*payload[0])}</section>')
    elif kind == "row3":
        body.append('<section class="set grid"><div class="row three">' + "".join(panel(*f, cls="panel framed") for f in payload) + "</div></section>")
    elif kind == "grid":
        body.append(f'<section class="set grid">{grid(payload)}</section>')
    else:
        body.append(f'<section class="set band"><p>{e(payload)}</p></section>')

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OVERTIME Episode 1</title>
<meta name="claude:search" content="OVERTIME Episode 1 is a vertical-scroll webtoon. You scroll down through photoreal comic panels with speech balloons, captions and sound effects, and short video clips play as they come into view, with sound once you tap the sound button. Three friends, a fabricator, a scientist and a gym trainer, fight a purple alien brute on a dark, fiery night. Also called a web comic or motion comic.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Bangers&family=Comic+Neue:ital,wght@0,400;0,700;1,700&display=swap" rel="stylesheet">
<style>
/* One dark world: a single 800px column on near-black, panels as the only light. */
:root{
  color-scheme: dark;
  --ink:#0b0b0f;         /* page */
  --gutter:#15151c;      /* panel frame shadow */
  --paper:#f6f1e4;       /* balloons */
  --type:#14110f;        /* balloon text */
  --hazard:#ff7a1a;      /* hi-vis orange accent */
  --arc:#59c8ff;         /* lightning blue */
  --muted:#9a97a6;
  --display:"Bangers","Impact","Arial Narrow",sans-serif;
  --letter:"Comic Neue","Comic Sans MS","Trebuchet MS",sans-serif;
}
*{box-sizing:border-box}
html{background:var(--ink)}
body{margin:0;background:#000;color:var(--paper);font-family:var(--letter);-webkit-font-smoothing:antialiased}
/* animated black-and-white pop-art backdrop: spinning sunburst rays under drifting halftone dots */
.bg{position:fixed;inset:0;overflow:hidden;z-index:0;background:#000;pointer-events:none}
.bg .rays{position:absolute;left:50%;top:50%;width:240vmax;height:240vmax;margin:-120vmax 0 0 -120vmax;
  background:repeating-conic-gradient(from 0deg,#fff 0 5deg,#000 5deg 10deg);animation:spin 140s linear infinite}
.bg .dots{position:absolute;inset:-40px;background-image:radial-gradient(circle,#000 0 36%,transparent 38%);background-size:18px 18px;
  -webkit-mask-image:radial-gradient(ellipse at center,transparent 10%,#000 80%);mask-image:radial-gradient(ellipse at center,transparent 10%,#000 80%);
  animation:drift 5s linear infinite}
.bg .dots.w{background-image:radial-gradient(circle,#fff 0 22%,transparent 24%);background-size:26px 26px;animation-duration:9s;animation-direction:reverse;
  -webkit-mask-image:radial-gradient(ellipse at center,#000 0,transparent 55%);mask-image:radial-gradient(ellipse at center,#000 0,transparent 55%)}
.bg .shade{position:absolute;inset:0;background:rgba(0,0,0,.38)}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes drift{to{background-position:18px 18px}}
.bg .dots.w{animation-name:driftw}
@keyframes driftw{to{background-position:26px 26px}}
@media (prefers-reduced-motion:reduce){.bg .rays,.bg .dots{animation:none}}
main{position:relative;z-index:1}
.col{max-width:800px;margin:0 auto;container-type:inline-size}
header.title{padding:40px 20px 32px;text-align:left;background:#000;border:4px solid var(--paper);margin:clamp(16px,4cqw,32px) clamp(10px,3cqw,24px) clamp(36px,9cqw,72px);box-shadow:8px 8px 0 var(--paper)}
header.title .ep{font:700 14px/1 var(--letter);letter-spacing:.18em;text-transform:uppercase;color:var(--hazard);margin:0 0 10px}
header.title h1{font:400 clamp(64px,19cqw,150px)/.86 var(--display);letter-spacing:.02em;margin:0;color:var(--paper);
  text-shadow:4px 4px 0 var(--hazard);text-wrap:balance}
header.title .log{margin:18px 0 0;max-width:34em;font-size:17px;line-height:1.45;color:var(--muted)}
.set{margin:0 0 clamp(36px,9cqw,72px)}
.set.grid{padding:0 clamp(10px,3cqw,24px);display:flex;flex-direction:column;gap:clamp(10px,3cqw,24px)}
.row{display:flex;gap:clamp(8px,2.2cqw,18px);align-items:flex-start}
.row.pair>.panel{flex:1 1 0;min-width:0}
.row.pair>.panel:nth-child(2){margin-top:11%}
.row.pair.two>.panel{flex:0 0 56%}
.row.pair.two>.panel:nth-child(2){margin-left:-12%;margin-top:16%;z-index:1}
.row.full>.panel{flex:1 1 100%}
.row.three>.panel{flex:1 1 0;min-width:0}
.panel{position:relative;margin:0;line-height:0;background:var(--gutter)}
.panel img,.panel video{display:block;width:100%;height:auto;max-width:100%}
.panel.framed{border:3px solid var(--paper);box-shadow:0 10px 30px rgba(0,0,0,.6)}
.set.band{background:#000;border-block:4px solid var(--paper);padding:clamp(40px,12cqw,96px) 16px;text-align:center}
.set.band p{margin:0;font:400 clamp(30px,8cqw,60px)/1 var(--display);letter-spacing:.08em;text-transform:uppercase;color:var(--paper)}

/* lettering */
.l{position:absolute;margin:0;line-height:1.18;z-index:2;max-width:62%}
.tl{top:4%;left:3.5%}.tr{top:4%;right:3.5%}.bl{bottom:5%;left:3.5%}.br{bottom:5%;right:3.5%}
.tc{top:4%;left:50%;transform:translateX(-50%)}.bc{bottom:5%;left:50%;transform:translateX(-50%)}
.ml{top:42%;left:3.5%}.mr{top:42%;right:3.5%}
.cap{background:var(--paper);color:var(--type);font:700 clamp(11px,2.5cqw,19px)/1.25 var(--letter);padding:.5em .7em;
  border:2px solid var(--type);box-shadow:3px 3px 0 var(--hazard);text-align:left}
.say{background:var(--paper);color:var(--type);font:700 clamp(11px,2.6cqw,20px)/1.2 var(--letter);padding:.55em .95em;
  border:2px solid var(--type);border-radius:1.6em;text-align:center;text-transform:uppercase;width:max-content}
.say.loud{font:400 clamp(22px,7cqw,56px)/1 var(--display);letter-spacing:.04em;color:#c8102e;border-width:3px;padding:.3em .6em}
.sfx{font:400 clamp(24px,8.5cqw,68px)/.95 var(--display);letter-spacing:.03em;color:var(--hazard);
  -webkit-text-stroke:1.5px var(--type);paint-order:stroke fill;text-shadow:3px 3px 0 var(--type);
  text-align:center;width:max-content;max-width:92%;text-wrap:balance}
.sfx.tl,.sfx.bl{rotate:-5deg}.sfx.tr,.sfx.br{rotate:4deg}
.small{font:italic 700 clamp(12px,3cqw,24px)/1 var(--letter);color:var(--arc);text-shadow:0 0 8px rgba(0,0,0,.9),0 0 2px #000;width:max-content}
.chat{display:flex;flex-direction:column;gap:.4em;align-items:flex-start;max-width:70%}
.chat .msg{background:var(--paper);color:var(--type);font:400 clamp(10px,2.3cqw,17px)/1.2 var(--letter);padding:.4em .8em;border-radius:1.1em}
.chat .msg b{margin-right:.5em;color:#b24a00}
.framed .cap,.framed .say{font-size:clamp(10px,2.2cqw,17px)}
.framed .say.loud{font-size:clamp(22px,6.5cqw,52px)}
.row.pair .sfx{font-size:clamp(18px,5.5cqw,44px)}
.row.pair .l{max-width:86%}

/* video */
.play{position:absolute;right:3%;bottom:5%;width:clamp(34px,7cqw,52px);aspect-ratio:1;border-radius:50%;border:2px solid var(--paper);
  background:rgba(0,0,0,.55);cursor:pointer;z-index:3;padding:0}
.play::before{content:"";position:absolute;inset:0;margin:auto;width:0;height:0;border-style:solid;
  border-width:.55em 0 .55em .9em;border-color:transparent transparent transparent var(--paper);font-size:clamp(12px,2.6cqw,18px);translate:.1em 0}
.vid.playing .play::before{width:.9em;height:1.1em;border-width:0 .3em;border-color:var(--paper);translate:0 0}
.play:focus-visible{outline:3px solid var(--arc);outline-offset:3px}
.vid .l.br{bottom:5%;right:14%}
.sound{position:fixed;right:max(14px,env(safe-area-inset-right));bottom:max(14px,env(safe-area-inset-bottom));z-index:20;
  font:400 20px/1 var(--display);letter-spacing:.06em;color:var(--type);background:var(--paper);border:3px solid var(--type);
  box-shadow:4px 4px 0 var(--hazard);padding:.55em .8em .5em;cursor:pointer;text-transform:uppercase}
.sound[aria-pressed="true"]{background:var(--hazard)}
.sound:focus-visible{outline:3px solid var(--arc);outline-offset:3px}
footer{padding:16px 20px;margin:0 clamp(10px,3cqw,24px) 72px;background:#000;border:3px solid var(--paper);color:var(--muted);font-size:15px;line-height:1.5}
footer p{margin:0 0 6px;max-width:40em}
</style>
</head>
<body>
<div class="bg" aria-hidden="true"><div class="rays"></div><div class="dots"></div><div class="dots w"></div><div class="shade"></div></div>
<audio id="bed" src="music.mp3" loop preload="none"></audio>
<button class="sound" id="sound-toggle" type="button" aria-pressed="false">Sound off</button>
<main class="col">
<header class="title">
  <p class="ep">Episode 1</p>
  <h1>OVERTIME</h1>
  <p class="log">A fabricator, a scientist and a gym rat clock out for Friday beers. Then the sky opens. Scroll down to read. Clips play by themselves as you reach them. Tap “Sound off” to hear them, with music.</p>
</header>
%%BODY%%
<footer>
  <p>Draft cut. Names, town and dialogue are placeholders.</p>
  <p>Tap the round button on a clip to pause or play it.</p>
</footer>
</main>
<script>
(function(){
  var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var vids = [].slice.call(document.querySelectorAll(".vid"));
  var soundOn = false, sb = document.getElementById("sound-toggle");
  sb.addEventListener("click", function(){
    soundOn = !soundOn;
    sb.setAttribute("aria-pressed", soundOn ? "true" : "false");
    sb.textContent = soundOn ? "Sound on" : "Sound off";
    vids.forEach(function(fig){ var v = fig.querySelector("video"); v.muted = !soundOn; v.volume = 0.9; });
    if(soundOn){ bed.volume = BED; var bp = bed.play(); if(bp && bp.catch){ bp.catch(function(){}); } duck(); }
    else { bed.pause(); }
  });
  /* music bed: loops while sound is on, and dips while a clip is playing */
  var bed = document.getElementById("bed"), BED = 0.32, DUCK = 0.12, ramp = null;
  function duck(){
    var busy = vids.some(function(f){ return f.classList.contains("playing"); });
    var target = busy ? DUCK : BED;
    clearInterval(ramp);
    ramp = setInterval(function(){
      var d = target - bed.volume;
      if(Math.abs(d) < 0.02){ bed.volume = target; clearInterval(ramp); return; }
      bed.volume = Math.max(0, Math.min(1, bed.volume + (d > 0 ? 0.02 : -0.02)));
    }, 40);
  }
  function set(fig, on){
    var v = fig.querySelector("video");
    if(on){ v.muted = !soundOn; var p = v.play(); if(p && p.catch){ p.catch(function(){ v.muted = true; var q = v.play(); if(q && q.catch){ q.catch(function(){ fig.classList.remove("playing"); }); } }); } fig.classList.add("playing"); }
    else { v.pause(); fig.classList.remove("playing"); }
    if(soundOn) duck();
  }
  vids.forEach(function(fig){
    fig.dataset.user = "";
    fig.querySelector(".play").addEventListener("click", function(){
      var v = fig.querySelector("video");
      fig.dataset.user = v.paused ? "play" : "pause";
      set(fig, v.paused);
    });
  });
  if(!("IntersectionObserver" in window)) return;
  var io = new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      var fig = en.target;
      if(en.isIntersecting && en.intersectionRatio > 0.55){
        if(!still && fig.dataset.user !== "pause") set(fig, true);
      } else { set(fig, false); if(fig.dataset.user === "play") fig.dataset.user = ""; }
    });
  }, {threshold:[0,0.55,1]});
  vids.forEach(function(f){ io.observe(f); });
})();
</script>
</body>
</html>
"""
EPISODES = {
    "ep2": ("2", "The aliens lost so badly that they sent an invitation. Three friends from Mill Falls go to meet a king. Scroll down to read. Clips play by themselves as you reach them. Tap “Sound off” to hear the music.",
            "OVERTIME Episode 2 is a vertical-scroll webtoon. You scroll down through photoreal comic panels with speech balloons, captions and sound effects, and short video clips play as they come into view, with music once you tap the sound button. Three friends are invited to a bright alien city and meet its king, who admits who sent the invasion. Also called a web comic or motion comic."),
    "ep3": ("3", "Three friends from Mill Falls break into the tallest tower in Manhattan to stop the man who hired an invasion. It does not go well. Scroll down to read. Clips play by themselves as you reach them. Tap “Sound off” to hear the music.",
            "OVERTIME Episode 3 is a vertical-scroll webtoon. You scroll down through photoreal comic panels with speech balloons, captions and sound effects, and short video clips play as they come into view, with music once you tap the sound button. Three friends break into an armoured villain's green-lit skyscraper, beat his comic minions, then lose and are locked in cells. Also called a web comic or motion comic."),
    "ep4": ("4", "Three friends from Mill Falls sit in three cells under a tower in Manhattan. Each of them remembers the worst day he ever had at the thing he is now good at. Scroll down to read. Clips play by themselves as you reach them. Tap “Sound off” to hear the music.",
            "OVERTIME Episode 4 is a vertical-scroll webtoon. You scroll down through photoreal comic panels with captions, speech balloons and sound effects, and short video clips play as they come into view, with music once you tap the sound button. Locked in cells, a welder, a scientist and a gym trainer each remember failing as teenagers and the person who taught them to try again, then a glowing crystal gives them a second chance. Also called a web comic or motion comic."),
    "ep5": ("5", "Three friends from Mill Falls get out of their cells with a glowing alien crystal and one more try at the man who wants to be king of Earth. This time they try it together. Scroll down to read. Clips play by themselves as you reach them. Tap “Sound off” to hear the music.",
            "OVERTIME Episode 5 is a vertical-scroll webtoon and the season finale. You scroll down through photoreal comic panels with captions, speech balloons and sound effects, and short video clips play as they come into view, with music once you tap the sound button. A welder, a scientist and a gym trainer break out of their cells with new powers, interrupt an armoured villain crowning himself on live television, beat him by working together, and go back to work on Monday. Also called a web comic or motion comic."),
}
if EP in EPISODES:
    num, log, meta = EPISODES[EP]
    PAGE = PAGE.replace("OVERTIME Episode 1", f"OVERTIME Episode {num}").replace('<p class="ep">Episode 1</p>', f'<p class="ep">Episode {num}</p>')
    a = PAGE.index('<p class="log">'); b = PAGE.index("</p>", a)
    PAGE = PAGE[:a] + '<p class="log">' + log + PAGE[b:]
    a = PAGE.index('<meta name="claude:search" content="'); b = PAGE.index('">', a)
    PAGE = PAGE[:a] + '<meta name="claude:search" content="' + meta + PAGE[b:]
(OUT / "index.html").write_text(PAGE.replace("%%BODY%%", "\n".join(body)), encoding="utf-8")
files = sorted(OUT.iterdir())
print(len(files), "files,", round(sum(f.stat().st_size for f in files) / 1e6, 1), "MB")
