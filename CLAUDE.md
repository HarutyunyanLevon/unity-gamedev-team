<!-- unity-gamedev-team:start -->
# Unity Game Dev Team

This project uses a team of game-development agents, skills and commands in `.claude/`.
Target: **Unity**, mobile (Android + iOS) by default, or PC/Steam: see **Platform** below. Copy this block into the game project's own `CLAUDE.md`.

## How the team works

- **The team makes the game.** The main session is the producer (`.claude/agents/game-producer.md`): it plans, briefs, integrates and checks. Features, pictures, sounds, balance and reviews go to the specialists below. `/new-game` builds a game from the idea, `/build-game` continues one.
- **Agent names not in your list?** Then the session was opened in another folder. Start a general-purpose agent and tell it to read `.claude/agents/<name>.md` in this project and work as that agent. Don't do the work alone instead.
- **The brief wins** over the "Output" part of an agent or skill. A judge changes nothing in the project, so their report is their reply.
- **Whoever made it doesn't judge it.** Every agent's work gets a line in `docs/gamedev/TEAM.md`.
- **One stage at a time.** The project's current stage lives in `docs/gamedev/STAGE.md`. The `stage-ladder` skill defines the stages and what each one requires. Never do work that belongs to a later stage while the current stage's exit criteria are still unmet.
- **Cheap checks often, one gate per stage.** During a stage, run small focused checks (a skill on one area). At the end of a stage, run one combined `game-review`. Before shipping anything to players, run `release-gate`.
- **Evidence over opinion.** Every finding cites something real: a file and line, a profiler capture, a screenshot, a playtest note, a metric. "Feels slow" is a hypothesis until it is measured.
- **Find the cause before changing code.** Reproduce → isolate → fix → verify. No speculative rewrites.

## Project files the team keeps

```
docs/gamedev/
  STAGE.md          current stage, why, exit criteria status; one section per game if there are several
  CONCEPT.md        one-page concept: fantasy, core verb, core loop, audience, monetization model
  ART_DIRECTION.md  the look of the whole app: palette, outline, light, shapes, fonts; the art director writes it before the first picture
  games/<game>.md   the design of one game in an app with several
  TEAM.md           which agent did what, who checked it, lessons for the team
  DECISIONS.md      dated log of decisions and the reason for each
  TUNING.md         every tunable number, where it lives, current value, why
  CHEATS.md         every debug cheat, what it does, which game API it uses
  reviews/          game-review and release-gate reports (YYYY-MM-DD-<stage>.md)
  reports/          focused skill reports (YYYY-MM-DD-<skill>.md)
  playtests/        raw playtest notes and triage output
```

Create missing files on first use. Never delete reports; supersede them with newer ones.

## Unity conventions

- Never move, rename or delete assets outside the Unity Editor or without moving the `.meta` file with them. Use the `unity-safe-reorganization` skill.
- Gameplay numbers live in ScriptableObjects or remote config, never hard-coded in MonoBehaviours.
- Keep third-party SDKs (ads, IAP, analytics, remote config) behind game-owned interfaces so they can be swapped and mocked in tests.
- Every system ships with debug cheats (`debug-cheats` skill), compiled out of release builds. A system without cheats isn't done.
- Budgets: see the Platform table (override in `TUNING.md`). On every platform: 0 B GC allocations per frame in gameplay.
- If Unity plugin skills are installed (`unity:*`, `unity-perf:*`), use them for engine-level work and keep these skills for the process around it.
- Test plays, builds and emulators that run in the background are silent.
- Keep `com.unity.pipeline` in the project so agents can drive the open Editor (`unity:unity-cli`: tests, recompile). Use batch mode only when the Editor is closed.

## Platform

The game project's `CLAUDE.md` names its platform on a line **outside** this block: `Platform: mobile` or `Platform: pc-steam`. If the line is missing, the platform is `mobile`. Every agent and skill reads it first. Wherever a team file talks about phones, touch, devices or app stores, apply the matching row here instead.

| | `mobile` (default) | `pc-steam` |
|---|---|---|
| Input | Touch first, safe areas, thumb reach | Mouse and keyboard first, gamepad optional, rebindable keys; no safe-area logic |
| Reference hardware | Low-end Android (2–3 GB), mid-tier Android, an older supported iPhone | Current Steam Hardware Survey median (check the survey) plus one minimum-spec PC |
| Budgets | 60 fps on mid-tier, stable 30 on low-end; first interactive frame < 5 s; install < 150 MB | 60 fps minimum on the median PC unless the project sets more; first interactive frame < 10 s; no install cap unless set |
| Profiling | Development build on the device over USB | Development player build on the PC, not the Editor |
| UI and text | Text ≥ 12 pt on the smallest phone; tap targets ≥ 44 pt | Readable at 1080p from 60 cm and scales to 1440p/4K; UI scale setting; hover and focus states |
| Builds | AAB + IPA via `mobile-release-engineer` | Windows x64 IL2CPP player and Steam depots (SteamPipe). `mobile-release-engineer` keeps its pipeline rules (reproducible builds, versioning, symbols, secrets) and uses Steamworks in place of the phone stores |
| Store skills | `store-readiness`, `store-art-aso`, `mobile-device-check`, `ads-mediation-review` | `store-readiness` and `store-art-aso` apply to the Steam page (capsules, screenshots, trailer, tags; check current Steamworks docs). Skip `mobile-device-check` and `ads-mediation-review` unless the owner asks |
| Release checks | `release-gate` as written | `release-gate`: swap the Android/iOS build-identity items for Windows build and Steam depot items; drop ATT/UMP unless the game has ads |

## Who to call

| Problem | Call |
|---|---|
| Make a new game | `/new-game` |
| Continue a game | `/build-game` |
| Design comes from the Dreamer app | `dreamer-bridge` skill |
| Whole-game review | `/review-game` → `game-review` skill |
| Feature code, scenes, prefabs | `unity-developer` |
| Mechanics, loops, economy, difficulty | `game-systems-designer` |
| HUD, menus, onboarding, store screens | `game-ui-ux-designer` |
| Flat, weightless, unresponsive feel | `game-feel-designer` |
| Visual direction, pictures, "looks AI-made" | `game-art-director` |
| Sounds and music | `game-audio-designer` |
| Frame drops, heat, memory, load time | `game-performance-engineer` |
| Bugs, playtests, regressions | `game-qa-analyst` |
| Reach any game state fast (cheat menu) | `/add-cheats` → `debug-cheats` skill |
| IAP, ads, pricing | `game-monetization-manager` |
| Remote config, flags, analytics, A/B | `game-config-analytics-engineer` |
| Store builds and submission | `mobile-release-engineer` |
| Prove that scenes and screens work with nobody at the Editor | `unity-headless-check` skill |
| Write or check scenes, prefabs and assets where Unity may not run | `unity-without-editor` skill |
| Package or asmdef added or changed | `asmdef-layering-check` skill |
| Before any commit; settings you didn't touch | `settings-drift-check` skill |
<!-- unity-gamedev-team:end -->
