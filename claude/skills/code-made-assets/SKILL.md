---
name: code-made-assets
description: Use when a game's pictures or sounds are drawn or synthesized by code and saved as image and audio files - item chains, icons, characters, scenery, effects, sound effects - or when such assets must be changed later.
---

# Code-Made Assets

Pictures as SVG written by small functions, sounds as sums of sines and noise, both baked into files that Unity imports. The files ship; the scripts stay in the repo.

## Keep the source

Put the scripts in `Tools/<game>/` at the project's root, outside `Assets/`, and commit them with the files they make. A script left in a temporary folder is gone the next time somebody wants one petal changed. One command must make everything again, and the same input must give the same bytes (seed every random number).

## Pictures

`reference/` has the helpers: `lib.js` (gradients, shapes, shadow, `save`), `draw.js` (every entry of a file's `all` becomes a PNG), `sheet.js` (contact sheet, and `proof` for the checks below), `unity.js` (pictures straight into the project with `.meta`, lasting guids and atlases; stops at a cut border or a guid used twice). Needs Node: `npm install @resvg/resvg-js`.

1. **Anchor first.** Open the app's existing art and `docs/gamedev/ART_DIRECTION.md`. Take the palette, outline, light and shadow from there. No such file yet: write half a page from the shipped art, as `game-art-director` says.
2. **Draw one chain or family**, put it on the game's real background at real size with `sheet.js`, and look at it. Show the owner. Only then draw the rest.
3. **Look at every sheet yourself**, at 100% and at the size on a phone. Check:
   - Neighbours in a chain, and all pieces of one board, differ by silhouette, not only by colour or size. `sheet.js proof` shows them small, as black shapes, grey and as the colour-blind see them.
   - **Judge a picture the way it is seen**: half covered and darkened too, if the game stacks or dims it. A picture whose only mark is on one side fails there.
   - Each step looks worth more than the one before.
   - Outline, light direction and shadow are the same everywhere. Nothing is cut off at the edge.
   - No opaque pixel lies on the border of a picture (`unity.js` checks): a cut looks fine alone and wrong in the scene.
   - Things that belong together (a flower and its bouquet) share their drawing code.
4. **Build from parts**: a petal, a leaf, a pot and a bow as functions, reused with other colours and sizes. Hand-written long paths look melted.
5. **Backdrops** are judged only as the whole screen: put the real layout (board, bars, characters at their scene positions) on top and look at it in 1080x1920, 1080x2400 and 1536x2048. Keep faces, doors and lamps out from under bars and buttons, let edges fade or run past the widest screen, and say in the report which object of the scene each picture fits, with its size.
6. **Game pieces** are judged on a mock board: the real cells, all kinds beside each other, at the size on a phone. Give light its own picture (`_light`, drawn additively), so that glow can pulse without a second drawing.
7. Faces: simple shapes, big eyes, few lines. They are the first thing that looks wrong.
8. **In Unity**: one atlas for what is on screen together, big backgrounds in none, sizes a multiple of what is shown, compression checked on gradients (banding). List size, pivot and place of each picture for the developer.
9. **Traps of resvg**: a pattern clipped far outside the picture crashes it; text needs `fontFiles` and `loadSystemFonts: false`, or it differs on each machine.

## Scenes full of things

For games where the player searches a picture. `reference/scene.js` (test: `scene.test.js`) puts a scene together from parts, cuts it into layers for Unity with their places in `scene.json`, and measures how well each thing can be found.

- **The picture is the game.** Draw one corner at final quality and show the owner before anything else is built on it.
- Everything the player can tap is its own layer, with real picture under it, because it leaves the scene when found. Everything else is joined.
- Draw a sheet with all parts first, every part standing on (0,0) = the middle of its bottom edge. Then the scene is only a list of places.
- `lit()` in `lib.js` puts the same light, shade and shadow on every part, and darkens what is deep in the shade. Nothing raised the look of the first scene more. Then one shaft of light, its pool on the floor, and darker corners.
- Fill with families of parts in many colours, sizes and turns. Place things where they would lie in life, with contact shadows, and hide them by overlap, by a similar colour or by a similar shape, never by making them unreadable.
- Look at the scene at the widest zoom and at the closest. At the widest it must read as a place, at the closest as things. The picture needs the screen's pixels times the largest zoom to stay sharp. Unity's importer shrinks everything above 2048 unless its max size is raised, and very large scenes need tiles.
- The numbers find what is unfair. They don't know about look-alikes nearby, so they only roughly sort things from easy to hard, and don't replace looking. A thing marked "hard to see" is moved, recoloured or taken off the list.
- Ask what the tutorial needs before placing things: one easy thing in the middle of the first view, one outside it, one small, one behind a door. A share such as "a third easy" needs a tolerance.
- Every place where the game shows the scene small (a card, a map) needs a picture for each state that players pay for.
- Clues are read against the picture: "blue cup" for a white cup with a blue rim is wrong. A shadow for a whole family must fit each of its members.
- Two things that fit the same word or picture on the list must both count, or one goes.

## Sounds

Python's standard library is enough: `wave`, `struct`, `math`.

- Building blocks: a tone that glides, a bell (partials at 1, 2.01 and 3.98 with faster decay for the high ones), filtered noise, and an envelope with an attack of 1 to 5 ms.
- Take notes from one pentatonic scale, so any two sounds fit.
- Set each clip's level by `ear_db`, not by its peak, and fade the last 12 ms.
- `python sounds.py <folder>` measures what `game-audio-designer` asks for: loudness by ear, what a phone speaker loses, peak, start, end. `together(...)` gives the peak of clips that sound at once. Never play them out loud.

## Output

The files, the scripts, the command that makes them, and the contact sheet or the sound list.
