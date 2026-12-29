# unity-gamedev-team

A team of Claude Code agents, skills and commands for building **Unity games**, from concept to live ops. Mobile (Android + iOS) by default, or PC/Steam: put `Platform: pc-steam` in the game project's `CLAUDE.md` (outside the team block).

**12 agents · 31 skills · 5 commands.** The main session is the producer. It briefs the specialists, puts their work together and lets a fresh agent judge it. Stages decide how much checking a piece of work needs.

## Install into a game project

The team lives in `claude/` in this repo. The installer copies it into your game's `.claude/` and adds the `CLAUDE.md` block.

```powershell
# Windows
.\install.ps1 -Project "D:\Projects\MyGame"
```
```bash
# macOS / Linux / Git Bash
./install.sh /path/to/MyGame
```

Run it again after changing the team: files that still are as the team once had them are updated or removed, files you edited in the game project are kept (`-Force` / `--force` overwrites them). It needs git, and this repo as a clone.

Then open Claude Code **in the game project's folder**, so that it finds the agents, and run `/new-game` or `/build-game`. In a session opened elsewhere, `/add-dir <project>` loads them too; without that, the producer starts general agents that read the files.

`docs/gamedev/TEAM.md` in the project records which agent did what, so you can see how much the team really made.

Manual install: copy `claude/` to `<project>/.claude/` and paste `CLAUDE.md` into the project's `CLAUDE.md`.

The team creates and maintains `docs/gamedev/` in your project (stage, concept, decisions, tuning, reviews, reports).

Optional: if the Unity plugin skills (`unity:*`, `unity-perf:*`) are installed, the team delegates engine-level work to them.

## Commands

| Command | What it does |
|---|---|
| `/new-game <idea>` | A whole game: design with the owner, contract, parallel build, feel pass, independent judges, fixes, real build |
| `/build-game [focus]` | The producer runs the current stage: plans, delegates, verifies, and runs the gate when ready |
| `/review-game [lens]` | One combined review of the whole game at its current stage |
| `/stage [n] [reason]` | Show the stage and its exit criteria, or set it by hand |
| `/add-cheats [system]` | Add dev-only debug cheats everywhere (or to one system) with an on-device cheat menu |

## Stages

0 Concept → 1 Prototype → 2 Vertical Slice → 3 Content/Alpha → 4 Beta/Soft Launch → 5 Release → 6 Live. See `claude/skills/stage-ladder/SKILL.md`.

## Agents

| Agent | Use for |
|---|---|
| `game-producer` | The main session's role: planning, briefing, integrating, checking |
| `unity-developer` | Gameplay code, scenes, prefabs, editor tooling |
| `game-systems-designer` | Mechanics, loops, progression, economy, difficulty |
| `game-ui-ux-designer` | HUD, menus, onboarding, store and reward screens |
| `game-feel-designer` | Input response, juice, impact, audio and haptic feedback |
| `game-art-director` | Visual direction, consistency, pictures drawn by code |
| `game-audio-designer` | Sound list, synthesized clips, loudness, variation |
| `game-performance-engineer` | Frame rate, memory, heat, load time, build size |
| `game-qa-analyst` | Bugs, exploratory testing, playtests, regressions |
| `game-monetization-manager` | IAP catalog, ads plan, offers, pricing |
| `game-config-analytics-engineer` | Remote config, flags, analytics, A/B tests, crash reporting |
| `mobile-release-engineer` | Build pipeline, signing, store tracks, rollouts, hotfixes |

## Skills

| Area | Skills |
|---|---|
| Pipeline | `stage-ladder`, `game-review`, `release-gate`, `dreamer-bridge` |
| Unity engineering | `unity-project-audit`, `unity-safe-reorganization`, `unity-dependency-audit`, `asmdef-layering-check`, `unity-debugging`, `unity-profiling`, `testable-by-design`, `unity-headless-check`, `unity-without-editor`, `debug-cheats` |
| Design and feel | `core-loop-review`, `ftue-review`, `difficulty-curve`, `economy-balance`, `ui-ux-audit`, `non-slop`, `tuning-workbench`, `code-made-assets` |
| Quality | `regression-check`, `playtest-triage`, `retrospective` |
| Mobile | `store-readiness`, `mobile-device-check`, `ads-mediation-review`, `store-art-aso`, `short-form-video` |

## Using it with Dreamer

If the design lives in the Dreamer app, run **Handoff** in Dreamer with the game repo as the handoff folder. That writes `docs/design/` and a Dreamer block into `CLAUDE.md`. The team then builds from those docs, asks design questions in `docs/design/QUESTIONS.md` (they show up in Dreamer), and can tick the build-plan card and add playtest cards if the project's `CLAUDE.md` names the Dreamer folder. See `claude/skills/dreamer-bridge/SKILL.md`.

## Notes

- Store requirements change often. Skills that touch store policy tell the agent to check current official docs instead of trusting fixed numbers.
- Original content. The roster was inspired by the publicly listed roles on gameskit.ai; no files from that product were used.
