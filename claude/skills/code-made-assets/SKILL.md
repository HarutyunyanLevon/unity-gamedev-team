---
name: code-made-assets
description: Use when a game's pictures or sounds are drawn or synthesized by code and saved as image and audio files - item chains, icons, characters, scenery, effects, sound effects - or when such assets must be changed later.
---

# Code-Made Assets

Pictures as SVG written by small functions, sounds as sums of sines and noise, both baked into files that Unity imports. The files ship; the scripts stay in the repo.

## Keep the source

Put the scripts in `Tools/<game>/` at the project's root, outside `Assets/`, and commit them with the files they make. A script left in a temporary folder is gone the next time somebody wants one petal changed. One command must make everything again, and the same input must give the same bytes (seed every random number).

## Pictures

`reference/` has the helpers: `lib.js` (gradients, shapes, shadow, `save`), `draw.js` (every entry of a file's `all` becomes a PNG), `sheet.js` (contact sheet). Needs Node: `npm install @resvg/resvg-js`.

1. **Anchor first.** Open the app's existing art and `ART_DIRECTION.md`. Take the palette, outline, light and shadow from there.
2. **Draw one chain or family**, put it on the game's real background at real size with `sheet.js`, and look at it. Show the owner. Only then draw the rest.
3. **Look at every sheet yourself**, at 100% and at the size on a phone. Check:
   - Neighbours in a chain differ by silhouette, not only by colour or size. Test in grayscale.
   - Each step looks worth more than the one before.
   - Outline, light direction and shadow are the same everywhere. Nothing is cut off at the edge.
   - No opaque pixel lies on the border of a picture. Check with a script: a cut looks fine alone and wrong in the scene.
   - Things that belong together (a flower and its bouquet) share their drawing code.
4. **Build from parts**: a petal, a leaf, a pot and a bow as functions, reused with other colours and sizes. Hand-written long paths look melted.
5. **Backdrops** are judged only as the whole screen: put the real layout (board, bars, characters at their scene positions) on top and look at it in 1080x1920, 1080x2400 and 1536x2048. Keep faces, doors and lamps out from under bars and buttons, let edges fade or run past the widest screen, and say in the report which object of the scene each picture fits, with its size.
6. Faces: simple shapes, big eyes, few lines. They are the first thing that looks wrong.
7. **In Unity**: one atlas per game, sizes a multiple of what is shown, compression checked on gradients (banding).

## Sounds

Python's standard library is enough: `wave`, `struct`, `math`.

- Building blocks: a tone that glides, a bell (partials at 1, 2.01 and 3.98 with faster decay for the high ones), filtered noise, and an envelope with an attack of 1 to 5 ms.
- Take notes from one pentatonic scale, so any two sounds fit.
- Normalize each clip to its own peak (0.15 to 0.35) and fade the last 12 ms.
- Measure as `game-audio-designer` describes. Never play them out loud.

## Output

The files, the scripts, the command that makes them, and the contact sheet or the sound list.
