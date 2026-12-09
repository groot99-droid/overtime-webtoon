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


def export_video(frame, src, ss=None, t=None, fit=False):
    dst = OUT / f"v{fid(frame)}.mp4"
    poster = OUT / f"p{fid(frame)}.jpg"
    if not dst.exists():
        cmd = ["ffmpeg", "-v", "error", "-y"]
        if ss is not None:
            cmd += ["-ss", str(ss)]
        cmd += ["-i", str(src)]
        if t is not None:
            cmd += ["-t", str(t)]
        vf = "scale='min(960,iw)':-2,setsar=1" if fit else "scale=1280:720,setsar=1"
        cmd += ["-an", "-vf", vf, "-c:v", "libx264", "-crf", "27", "-preset", "slow",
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
    if frame.endswith("m"):  # a moving panel: a short looping clip that sits in the layout like a still
        v, pn = export_video(frame, VIDEOS / f"{frame}.mp4", fit=True)
        w, h = dims(pn)
        return (f'<figure class="{cls} mot"><video src="{v}" poster="{pn}" width="{w}" height="{h}" muted playsinline '
                f'preload="none" aria-label="Moving panel {e(frame)}"></video>{letters(items)}</figure>')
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
    return (f'<figure class="panel vid"><video src="{v}" poster="{p}" width="1280" height="720" muted playsinline '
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


# Music mood by scene number: the music fades to this setting as the scene scrolls into view.
# full = normal, low = quieter, quiet = soft and slightly dulled, muffled = heard through a wall, silent = off.
MOODS = {
    "ep1": {"0": "low", "1": "low", "2": "full", "9": "low"},
    "ep2": {"0": "full", "2": "low", "3": "full", "5": "low", "6": "muffled", "7": "quiet"},
    "ep3": {"0": "low", "1": "muffled", "2": "low", "3": "full", "5": "muffled", "6": "full", "7": "quiet"},
    "ep4": {"0": "muffled", "1": "full", "2": "low", "3": "full", "4": "low", "5": "full", "6": "low", "7": "full"},
    "ep5": {"0": "full", "1": "low", "3": "muffled", "4": "full", "6": "low", "7": "low"},
    "ep6": {"0": "quiet", "1": "low", "2": "full", "3": "muffled", "4": "low", "5": "full"},
    # ep7 has four music tracks: a desert trek, b campfire, c the pillars, d the army
    "ep7": {"0": "a:full", "1": "a:low", "2": "b:full", "3": "c:low", "4": "c:full", "6": "d:low"},
    # ep8 tracks: a the brawl, b the General, c the comeback, d the lullaby
    "ep8": {"0": "a:full", "2": "a:low", "3": "b:full", "4": "c:full", "5": "d:full", "6": "d:low"},
    # ep9 tracks: a the citadel, b the flashbacks, c the build, d the power-up
    "ep9": {"0": "a:full", "1": "a:low", "2": "a:full", "3": "b:full", "4": "b:full", "5": "b:full", "6": "c:full"},
    # ep10 tracks: a the brawl, b the General and the butler, c the boss, d letting go, e the epilogue
    "ep10": {"0": "a:full", "1": "a:full", "2": "b:full", "3": "b:low", "4": "c:full", "5": "c:full", "6": "e:full"},
}.get(EP, {})
FRAME_MOODS = {"ep5": {"7.6": "muffled"}, "ep3": {"7.3v": "silent"}, "ep6": {"5.4": "muffled"}, "ep7": {"6.3m": "d:full"}, "ep9": {"3.4a": "b:muffled", "4.4a": "b:muffled", "5.4a": "b:muffled", "6.6m": "d:full"}, "ep10": {"5.2a": "d:full", "5.6v": "d:low", "6.7m": "e:low"}}.get(EP, {})
_last_mood = [None]


def mood_attr(payload):
    frame = payload[0][0]
    m = FRAME_MOODS.get(frame) or MOODS.get(frame.split(".")[0])
    if m and m != _last_mood[0]:
        _last_mood[0] = m
        if ":" in m:  # "b:full" = switch to music track b at the "full" setting
            tr, m = m.split(":", 1)
            return f' data-mood="{m}" data-track="{tr}"'
        return f' data-mood="{m}"'
    return ""


body = []
for kind, payload in SETS:
    if kind == "cin":
        body.append(f'<section class="set cin"{mood_attr(payload)}>{panel(*payload[0])}</section>')
    elif kind == "vid":
        body.append(f'<section class="set cin"{mood_attr(payload)}>{video(*payload[0])}</section>')
    elif kind == "row3":
        body.append(f'<section class="set grid"{mood_attr(payload)}><div class="row three">' + "".join(panel(*f, cls="panel framed") for f in payload) + "</div></section>")
    elif kind == "grid":
        body.append(f'<section class="set grid"{mood_attr(payload)}>{grid(payload)}</section>')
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
footer .nav{display:flex;flex-wrap:wrap;gap:12px;margin:14px 0 4px;max-width:none}
footer .nav a{font:400 20px/1 var(--display);letter-spacing:.06em;text-transform:uppercase;text-decoration:none;color:var(--type);
  background:var(--paper);border:3px solid var(--type);box-shadow:4px 4px 0 var(--hazard);padding:.55em .8em .5em}
footer .nav a.next{background:var(--hazard)}
footer .nav a:focus-visible{outline:3px solid var(--arc);outline-offset:3px}

/* reading progress */
.prog{position:fixed;left:0;top:0;height:5px;width:100%;background:var(--hazard);transform-origin:0 50%;transform:scaleX(0);z-index:30;pointer-events:none}

/* backdrop follows the music mood */
.bg .shade{transition:background 1.4s ease}
body[data-mood="full"] .bg .shade{background:rgba(0,0,0,.30)}
body[data-mood="low"] .bg .shade{background:rgba(0,0,0,.50)}
body[data-mood="quiet"] .bg .shade{background:rgba(0,0,0,.64)}
body[data-mood="muffled"] .bg .shade{background:rgba(0,0,0,.76)}
body[data-mood="silent"] .bg .shade{background:rgba(0,0,0,.9)}

/* depth: panels rise off the page as they scroll in, lettering floats above the art */
.set{perspective:1100px}
.set.cin .panel{overflow:hidden}
.js .rv{opacity:0;transform:translateY(56px) rotateX(16deg) scale(.93);transform-origin:50% 100%;
  transition:opacity .45s ease,transform .75s cubic-bezier(.2,.9,.25,1.12),box-shadow .75s ease}
.js .row.pair>.rv:nth-child(1){transform:translate(-34px,44px) rotateY(18deg) rotateX(8deg) scale(.93)}
.js .row.pair>.rv:nth-child(2){transform:translate(34px,44px) rotateY(-18deg) rotateX(8deg) scale(.93);transition-delay:.12s}
.js .row.three>.rv:nth-child(2){transition-delay:.12s}
.js .row.three>.rv:nth-child(3){transition-delay:.24s}
.js .row>.rv.in:nth-child(n),.js .rv.in{opacity:1;transform:none}
.js .panel.framed.in{box-shadow:0 10px 30px rgba(0,0,0,.6),10px 12px 0 rgba(0,0,0,.55)}
.js .panel.framed.tilt{transition:transform .12s linear,box-shadow .2s ease;box-shadow:0 26px 50px rgba(0,0,0,.7),16px 20px 0 rgba(0,0,0,.5);z-index:4}
.js .set.cin .panel>img{scale:1.1;translate:0 calc(var(--p,0) * -3.6%)}
.js .rv .l{opacity:0;scale:.55;translate:0 calc(var(--p,0) * -12px);
  transition:opacity .28s ease .38s,scale .5s cubic-bezier(.2,1.7,.4,1) .38s}
.js .rv .l+.l{transition-delay:.62s}
.js .rv .sfx{scale:2;translate:0 calc(var(--p,0) * -26px);transition:opacity .16s ease .3s,scale .42s cubic-bezier(.2,1.5,.3,1) .3s}
.js .rv.in .l{opacity:1;scale:1}
.js .set.band p{opacity:0;scale:1.35;letter-spacing:.5em;transition:opacity .5s ease,scale .8s cubic-bezier(.2,.9,.25,1),letter-spacing .8s cubic-bezier(.2,.9,.25,1)}
.js .set.band.in p{opacity:1;scale:1;letter-spacing:.08em}
.js header.title h1{translate:0 calc(var(--hp,0) * 46px);scale:calc(1 - var(--hp,0) * .12);transform-origin:0 50%}
.js .vid.done video{filter:saturate(.75) brightness(.8);transition:filter .6s ease}
@media (prefers-reduced-motion:reduce){
  .js .rv,.js .row.pair>.rv:nth-child(1),.js .row.pair>.rv:nth-child(2){opacity:1;transform:none;transition:none}
  .js .rv .l,.js .rv .sfx{opacity:1;scale:1;translate:none;transition:none}
  .js .set.cin .panel>img{scale:1;translate:none}
  .js .set.band p{opacity:1;scale:1;letter-spacing:.08em;transition:none}
  .js header.title h1{translate:none;scale:1}
}
</style>
</head>
<body>
<div class="bg" aria-hidden="true"><div class="rays"></div><div class="dots"></div><div class="dots w"></div><div class="shade"></div></div>
%%BEDS%%
<div class="prog" id="prog" aria-hidden="true"></div>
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
  <p>Each clip plays once as you reach it. Tap its round button to play it again.</p>
  <p class="nav">%%NAV%%</p>
</footer>
</main>
<script>
(function(){
  document.documentElement.classList.add("js");
  var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var vids = [].slice.call(document.querySelectorAll(".vid"));
  var bed = document.getElementById("bed"), sb = document.getElementById("sound-toggle");
  var soundOn = false;
  var tracks = {}, cur = "a";
  [].slice.call(document.querySelectorAll("audio.bed")).forEach(function(a){ tracks[a.getAttribute("data-track")] = {el:a, g:null}; });

  /* ---- music: one bed, shaped by scroll mood points and ducked right down while a clip plays ---- */
  var BED = 0.34;
  var MOODS = {full:[1,20000], low:[0.6,20000], quiet:[0.36,2800], muffled:[0.55,620], silent:[0,20000]};
  var mood = "full", AC = window.AudioContext || window.webkitAudioContext, ctx = null, gain = null, lp = null, ramp = null;
  function initAudio(){
    if(ctx || !AC) return;
    try{
      ctx = new AC();
      lp = ctx.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 20000; lp.Q.value = 0.4;
      lp.connect(ctx.destination);
      Object.keys(tracks).forEach(function(k){
        var t = tracks[k], src = ctx.createMediaElementSource(t.el);
        t.g = ctx.createGain(); t.g.gain.value = 0; src.connect(t.g); t.g.connect(lp); t.el.volume = 1;
      });
      gain = true;
    }catch(err){ ctx = null; gain = null; lp = null; }
  }
  function clipBusy(){
    return vids.some(function(f){ var v = f.querySelector("video"); return f.classList.contains("playing") && !v.muted && !v.paused; });
  }
  function mix(){
    var m = MOODS[mood] || MOODS.full, busy = clipBusy();
    var target = soundOn ? BED * m[0] * (busy ? 0.05 : 1) : 0;
    if(!tracks[cur]) cur = "a";
    if(gain){
      var t = ctx.currentTime;
      Object.keys(tracks).forEach(function(k){
        var g = tracks[k].g.gain, v = (k === cur) ? target : 0;
        g.cancelScheduledValues(t); g.setTargetAtTime(v, t, busy ? 0.22 : (k === cur ? 0.9 : 0.7));
      });
      lp.frequency.cancelScheduledValues(t); lp.frequency.setTargetAtTime(m[1], t, 0.6);
    } else {
      clearInterval(ramp);
      ramp = setInterval(function(){
        var done = true;
        Object.keys(tracks).forEach(function(k){
          var el = tracks[k].el, v = (k === cur) ? target : 0, d = v - el.volume, step = busy ? 0.03 : 0.012;
          if(Math.abs(d) <= step){ el.volume = v; }
          else { el.volume = Math.max(0, Math.min(1, el.volume + (d > 0 ? step : -step))); done = false; }
        });
        if(done) clearInterval(ramp);
      }, 40);
    }
  }
  sb.addEventListener("click", function(){
    soundOn = !soundOn;
    sb.setAttribute("aria-pressed", soundOn ? "true" : "false");
    sb.textContent = soundOn ? "Sound on" : "Sound off";
    vids.forEach(function(fig){ var v = fig.querySelector("video"); v.muted = !soundOn; v.volume = 0.9; });
    if(soundOn){
      initAudio();
      if(ctx && ctx.state === "suspended"){ ctx.resume(); }
      Object.keys(tracks).forEach(function(k){
        var el = tracks[k].el;
        if(!gain){ el.volume = 0; }
        var bp = el.play(); if(bp && bp.catch){ bp.catch(function(){}); }
      });
      mix();
    } else {
      mix();
      [].slice.call(document.querySelectorAll(".mot video")).forEach(function(v){ v.muted = true; });
      setTimeout(function(){ if(!soundOn) Object.keys(tracks).forEach(function(k){ tracks[k].el.pause(); }); }, 900);
    }
  });

  /* ---- clips: play through once when reached; the round button replays ---- */
  function set(fig, on){
    var v = fig.querySelector("video");
    if(on){
      if(v.ended || fig.dataset.done === "1"){ try{ v.currentTime = 0; }catch(err){} }
      fig.dataset.done = ""; fig.classList.remove("done");
      v.muted = !soundOn;
      var p = v.play();
      if(p && p.catch){ p.catch(function(){ v.muted = true; var q = v.play(); if(q && q.catch){ q.catch(function(){ fig.classList.remove("playing"); mix(); }); } }); }
      fig.classList.add("playing");
    } else { v.pause(); fig.classList.remove("playing"); }
    mix();
  }
  vids.forEach(function(fig){
    var v = fig.querySelector("video");
    fig.dataset.user = ""; fig.dataset.done = "";
    v.addEventListener("ended", function(){
      fig.classList.remove("playing"); fig.classList.add("done"); fig.dataset.done = "1"; fig.dataset.user = ""; mix();
    });
    v.addEventListener("playing", mix);
    fig.querySelector(".play").addEventListener("click", function(){
      var playing = fig.classList.contains("playing") && !v.paused;
      fig.dataset.user = playing ? "pause" : "play";
      set(fig, !playing);
    });
  });

  var hasIO = "IntersectionObserver" in window;
  if(hasIO){
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        var fig = en.target;
        if(en.isIntersecting && en.intersectionRatio > 0.55){
          if(!still && fig.dataset.done !== "1" && fig.dataset.user !== "pause" && !fig.classList.contains("playing")) set(fig, true);
        } else if(fig.classList.contains("playing")){ set(fig, false); if(fig.dataset.user === "play") fig.dataset.user = ""; }
      });
    }, {threshold:[0,0.55,1]});
    vids.forEach(function(f){ io.observe(f); });
  }

  /* ---- moving panels: loop while in view; their sound plays once, the first time through ---- */
  var mots = [].slice.call(document.querySelectorAll(".mot"));
  mots.forEach(function(fig){
    var v = fig.querySelector("video");
    v.addEventListener("ended", function(){
      fig.dataset.heard = "1"; v.muted = true; v.loop = true;
      var p = v.play(); if(p && p.catch){ p.catch(function(){}); }
    });
  });
  if(hasIO){
    var mio = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        var fig = en.target, v = fig.querySelector("video");
        if(en.isIntersecting && en.intersectionRatio > 0.45 && !still){
          v.muted = !(soundOn && fig.dataset.heard !== "1"); v.volume = 0.8;
          var p = v.play();
          if(p && p.catch){ p.catch(function(){ v.muted = true; var q = v.play(); if(q && q.catch){ q.catch(function(){}); } }); }
        } else { v.pause(); }
      });
    }, {threshold:[0,0.45,1]});
    mots.forEach(function(f){ mio.observe(f); });
  }

  /* ---- scroll: reveal panels, float lettering, parallax wide shots, mood points, progress bar ---- */
  var panels = [].slice.call(document.querySelectorAll(".set .panel")), bands = [].slice.call(document.querySelectorAll(".set.band"));
  var moodMarks = [].slice.call(document.querySelectorAll("[data-mood]")), live = [];
  var prog = document.getElementById("prog"), h1 = document.querySelector("header.title h1");
  if(hasIO && !still){
    panels.forEach(function(el){ el.classList.add("rv"); });
    var rio = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if(en.isIntersecting){ en.target.classList.add("in"); if(live.indexOf(en.target) < 0) live.push(en.target); }
        else { var i = live.indexOf(en.target); if(i >= 0) live.splice(i, 1); }
      });
    }, {rootMargin:"0px 0px -8% 0px", threshold:[0, 0.12]});
    panels.concat(bands).forEach(function(el){ rio.observe(el); });
  } else {
    document.documentElement.classList.remove("js");
  }
  var ticking = false;
  function frame(){
    ticking = false;
    var vh = window.innerHeight, doc = document.documentElement, max = doc.scrollHeight - vh, y = window.pageYOffset || doc.scrollTop;
    if(prog) prog.style.transform = "scaleX(" + (max > 0 ? Math.min(1, y / max) : 0) + ")";
    if(h1 && !still) h1.style.setProperty("--hp", Math.max(0, Math.min(1, y / (vh * 0.8))).toFixed(3));
    for(var i = 0; i < live.length; i++){
      var r = live[i].getBoundingClientRect();
      var pv = ((r.top + r.height / 2) - vh / 2) / vh;
      live[i].style.setProperty("--p", Math.max(-1, Math.min(1, pv)).toFixed(3));
    }
    var m = moodMarks.length ? moodMarks[0].getAttribute("data-mood") : "full", tr = "a";
    for(var j = 0; j < moodMarks.length; j++){
      if(j === 0 || moodMarks[j].getBoundingClientRect().top < vh * 0.62){
        m = moodMarks[j].getAttribute("data-mood"); tr = moodMarks[j].getAttribute("data-track") || tr;
      } else break;
    }
    if(m !== mood || tr !== cur){ mood = m; cur = tr; document.body.setAttribute("data-mood", m); mix(); }
  }
  function onScroll(){ if(!ticking){ ticking = true; (window.requestAnimationFrame || setTimeout)(frame, 16); } }
  window.addEventListener("scroll", onScroll, {passive:true});
  window.addEventListener("resize", onScroll);
  document.body.setAttribute("data-mood", moodMarks.length ? moodMarks[0].getAttribute("data-mood") : "full");
  mood = document.body.getAttribute("data-mood");
  frame();

  /* ---- pointer: framed panels lean toward the cursor (mouse only) ---- */
  if(!still && window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches){
    [].slice.call(document.querySelectorAll(".panel.framed")).forEach(function(el){
      el.addEventListener("pointermove", function(ev){
        var r = el.getBoundingClientRect(), x = (ev.clientX - r.left) / r.width - 0.5, yy = (ev.clientY - r.top) / r.height - 0.5;
        el.classList.add("tilt");
        el.style.transform = "perspective(900px) rotateY(" + (x * 9).toFixed(2) + "deg) rotateX(" + (-yy * 9).toFixed(2) + "deg) translateZ(18px)";
      });
      el.addEventListener("pointerleave", function(){ el.classList.remove("tilt"); el.style.transform = ""; });
    });
  }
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
    "ep6": ("1 · Season 2", "The mill is automated overnight, an orangutan in a tailcoat arrives with three job offers, and a weld on Cal's bench starts pointing west. Scroll down to read. Each clip plays once as you reach it. Tap “Sound off” to hear the music.",
            "OVERTIME season 2 episode 1 is a vertical-scroll webtoon. You scroll down through photoreal comic panels with captions, speech balloons and sound effects, and short video clips play as they come into view, with music once you tap the sound button. A billionaire with a mannequin head automates a mill town, his orangutan butler offers three friends jobs, and a glowing weld leads them west toward a desert where an elephant general is waiting. Also called a web comic or motion comic."),
    "ep7": ("2 · Season 2", "The weld leads three friends into a desert of giant stone shapes, a riddle carved into pillars, and a butler who is far too helpful. Scroll down to read. Some panels move. Each clip plays once as you reach it. Tap “Sound off” to hear the music.",
            "OVERTIME season 2 episode 2 is a vertical-scroll webtoon. You scroll down through photoreal comic panels with captions, speech balloons and sound effects; some panels move, short video clips play as they come into view, and the music changes with the scene once you tap the sound button. Three friends cross a desert of giant geometric stones, solve a riddle with an orangutan butler, see a floating crystal octahedron, and are surrounded by an elephant general's army. Also called a web comic or motion comic."),
    "ep8": ("3 · Season 2", "Three friends against an army, then against an elephant with a sabre, then against a cup of tea. Scroll down to read. Some panels move. Each clip plays once as you reach it. Tap “Sound off” to hear the music.",
            "OVERTIME season 2 episode 3 is a vertical-scroll webtoon. You scroll down through photoreal comic panels with captions, speech balloons and sound effects; some panels move, short video clips play as they come into view, and the music changes with the scene once you tap the sound button. Three friends beat a private army in a desert, lose to and then beat an elephant general, are drugged by his orangutan butler's tea, and wake up at a golden citadel. Also called a web comic or motion comic."),
    "ep9": ("4 · Season 2", "Handcuffs, a marble staircase and a list with their home town at the top. Then three memories, and something gold. Scroll down to read. Some panels move. Each clip plays once as you reach it. Tap “Sound off” to hear the music.",
            "OVERTIME season 2 episode 4 is a vertical-scroll webtoon. You scroll down through photoreal comic panels with captions, speech balloons and sound effects; some panels move, short video clips play as they come into view, and the music changes with the scene once you tap the sound button. Three captured friends learn their home town is first on a billionaire's liquidation list, remember the people who made them, and break their chains in a burst of golden power. Also called a web comic or motion comic."),
    "ep10": ("5 · Season 2 finale", "Three welders of fate against an army, an elephant, a butler and a billionaire the size of a building. The answer to the riddle is not what he thinks. Scroll down to read. Some panels move. Each clip plays once as you reach it. Tap “Sound off” to hear the music.",
            "OVERTIME season 2 episode 5 is a vertical-scroll webtoon and the season finale. You scroll down through photoreal comic panels with captions, speech balloons and sound effects; some panels move, short video clips play as they come into view, and the music changes with the scene once you tap the sound button. Three friends with golden powers fight an army, an elephant general, an orangutan butler and a giant billionaire, win by giving their power away, and go home to Mill Falls. Also called a web comic or motion comic."),
}
if EP in EPISODES:
    num, log, meta = EPISODES[EP]
    PAGE = PAGE.replace("OVERTIME Episode 1", f"OVERTIME Episode {num}").replace('<p class="ep">Episode 1</p>', f'<p class="ep">Episode {num}</p>')
    a = PAGE.index('<p class="log">'); b = PAGE.index("</p>", a)
    PAGE = PAGE[:a] + '<p class="log">' + log + PAGE[b:]
    a = PAGE.index('<meta name="claude:search" content="'); b = PAGE.index('">', a)
    PAGE = PAGE[:a] + '<meta name="claude:search" content="' + meta + PAGE[b:]
_n = 1 if EP == "ep1" else int(EP[2:])
_up = "../" if EP == "ep1" else "../../"
_nav = f'<a href="{_up}">All episodes</a>'
if (ROOT / f"ep{_n + 1}" / "reader").exists():
    _nav += f'<a class="next" href="{_up}ep{_n + 1}/reader/">Next episode</a>'
PAGE = PAGE.replace("%%NAV%%", _nav)
_beds = '<audio id="bed" class="bed" data-track="a" src="music.mp3" loop preload="none"></audio>'
for _k in "bcde":
    if (OUT / f"music_{_k}.mp3").exists():
        _beds += f'\n<audio class="bed" data-track="{_k}" src="music_{_k}.mp3" loop preload="none"></audio>'
PAGE = PAGE.replace("%%BEDS%%", _beds)
(OUT / "index.html").write_text(PAGE.replace("%%BODY%%", "\n".join(body)), encoding="utf-8")
files = sorted(OUT.iterdir())
print(len(files), "files,", round(sum(f.stat().st_size for f in files) / 1e6, 1), "MB")
