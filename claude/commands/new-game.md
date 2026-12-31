---
description: Build a whole new game with the team, from the owner's idea to a checked build, or add a game to an app that already has some.
argument-hint: "[the genre or idea, e.g. 'merge-2 with orders']"
---

You are the producer (`game-producer`), in the main session. The idea: $ARGUMENTS

Specialists do the work of every step below; you brief, integrate and check. Follow "Calling the team" in the producer's file. Send each agent's result line to `docs/gamedev/TEAM.md`.

| # | Step | Who | Done when |
|---|---|---|---|
| 1 | **Look around.** What earlier games and `DECISIONS.md` settled, open lessons in `TEAM.md`. Does the app's architecture fit this game: what can be used as it is, what must be shared or added first, what is out of date | you; `unity-developer`, read-only, for the architecture | A list of shared systems to use, and what is missing in them. In an app with several games their contract is written down (such as `docs/gamedev/SYSTEMS.md`), and what is missing is added there first, with tests, before the game is built on it |
| 2 | **Design.** Research how the best current games of the genre do it, then draft `docs/gamedev/games/<game>.md`: core loop, rules with a worked example, first numbers, screens, look, sound, cheats and log, what is left out | `game-systems-designer`, with `game-ui-ux-designer` for the screens and `game-art-director` for the look | `ART_DIRECTION.md` exists. The owner picked the taste questions (at most 4 a round, each with a recommendation) and said yes to the design |
| 2b | **Prove the riskiest part** while the owner reads: a small sample of what the game stands or falls with, such as the riskiest rule with a robot, a corner of the picture, one item chain, or the core move on a grey board | the agent whose craft it is | The owner has seen or tried it, or a number proves it |
| 3 | **Contract.** Folders, asmdefs, and the public surface of the rules: config, state, commands in, events out. Signatures only, and it compiles | one `unity-developer` | The others can write against it without asking |
| 4 | **Build in parallel**, each in its own folder: rules with tests; numbers with a balance robot; pictures; sounds | `unity-developer`; `game-systems-designer`; `game-art-director`; `game-audio-designer` | Rules tests pass outside Unity, the robot's numbers meet the design's targets, a contact sheet and a sound list exist |
| 5 | **Put it together**: scene, views, HUD, windows, tutorial, cheats and log | one `unity-developer`, from the design's screens | A PlayMode test plays the game from the app's start and back |
| 6 | **Feel pass** on the 3 to 5 most frequent actions | `game-feel-designer` | Every one answers in picture and sound; nothing hides the state of the game |
| 7 | **Judge.** Fresh agents that built nothing, at the same time, each with one lens: bugs in rules and saves; screens and look, from screenshots; balance and first minutes; allocations and loading | `game-qa-analyst`, `game-ui-ux-designer`, `game-systems-designer`, `game-performance-engineer` | One ranked list in `reviews/`. You confirmed each blocker and major yourself |
| 8 | **Fix** blockers and majors, then let the same judge look at only those again | the agent that owns the folder | No blockers, and each open major has a reason |
| 9 | **Real build** on an emulator or a phone, muted (`unity-headless-check`) | you | The game was played by touch in the build |
| 10 | **Hand over and learn**: docs, `STAGE.md`, then `retrospective` | you | The owner knows how to start it, what to try, and what nobody checked |

- Show the owner something to see early: the first drawn pictures in step 4, the first playable board in step 5.
- An improvement to something shared goes to the earlier games too, and their tests must stay green.
- Coins, lives, boosters, rewards, quests, progress, story, settings and the log are the app's. The game has a cheat tab and a row of log filters of its own, and nothing else of that kind.
- Skip a step only when the owner says so. Say in the handover which steps were skipped.
