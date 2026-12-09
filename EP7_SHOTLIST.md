# OVERTIME season 2, episode 2 "The Desert of Platonic Solids" — production log (2026-12-09)

On disk this is `ep7/`. Reader: `ep7/reader/`. Not on the public site yet.

## What is new in this episode (owner request, 2026-12-09)
- More stills: 53 (season 1 episodes had 45 to 60 including clip frames; S2E1 had 39).
- Moving panels: 10 stills animated with Kling 3.0 (4 s, silent render, 6 credits each). They loop while on screen.
  Their sound plays once, on the first pass.
- More music changes: four 60 s tracks (desert trek, campfire, pillars, army) that cross-fade at scene changes.
- More sound: every clip and every moving panel has library sound mixed in (15 sounds).

## Scenes
0. The highway ends; the desert of shapes (0.1v, 0.2a-c, 0.3m)
1. The trek (1.1m, 1.2a-c, 1.3m, 1.4a-b, 1.5)
2. Camp, night one (2.1m, 2.2a-c, 2.4a-b, 2.3m)
3. The Pillars of the Shapes (3.1v, 3.2a-c, 3.3m, 3.4a-b)
4. Dr. Orang takes tea (4.1, 4.2a-c, 4.3a-b, 4.4m, 4.5a-b)
5. The riddle and the Octahedron (5.1m, 5.2a-c, 5.3v, 5.4a-b)
6. Elephantus Pass (6.1m, 6.2a-b, 6.3m, 6.4a-b, 6.5v, 6.6a-b, 6.7)

## Spend
Balance 1,602.04 before, 1,347.41 after: 254.63 for this episode
(53 stills on Nano Banana 3 = 39.75, 4 Cinema Studio clips = 120, 10 Kling moving panels = 60, 4 music tracks = 34.88).
Season 2 so far: 421.32 of 1,700. Left for three episodes: 1,278.68.

## Known flaws
- 5.4b: Cal is standing in front of a construction site, not the desert.
- Sets drift: the pillars are free-standing columns in 3.1v and 5.1m, but scenes 3.4 and 4 look like a carved rock temple.
- 5.1m shows four small figures (the three plus Orang), 6.3m and 6.7 show three.
- Nobody has listened to the sound or the music cross-fades; levels were set by meter only.

## Reader changes (tools/build_reader.py)
- Frames ending in `m` are moving panels (`<figure class="... mot">`), exported at their own aspect ratio.
- `MOODS` values may be `track:mood`, for example `"b:full"`; tracks are `music.mp3` (a), `music_b.mp3`, `music_c.mp3`, `music_d.mp3`.
