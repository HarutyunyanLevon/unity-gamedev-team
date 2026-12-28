---
name: testable-by-design
description: Use when building or changing game systems so that unit tests, bot playthroughs, soak runs and balance simulations can run fast and headless - separating rules from Unity, making time and randomness controllable, and adding test hooks.
---

# Testable by Design

Games are hard to test when rules live inside MonoBehaviours, depend on real time and unseeded randomness, and can only be checked by a human playing. Fix the structure, and tests, bots and balance sims become cheap.

## Structural rules

1. **Rules in plain C#.** Core logic (board state, combat math, economy, progression, save data) lives in classes with no `UnityEngine` dependency where practical. MonoBehaviours are adapters: they read input, call the rules, and render the result.
2. **Deterministic randomness.** Inject a seeded random source (`System.Random` or a custom PRNG) instead of calling `UnityEngine.Random` from rules. Same seed, same game.
3. **Injected time.** Rules take `deltaTime` or a clock interface as input, never `Time.time` or `DateTime.Now` directly. This enables fast-forward and daily-reward tests.
4. **Commands in, events out.** Player actions are command objects (`Merge(a, b)`, `Cast(at)`); rule outcomes are events. Bots send the same commands players do.
5. **Data from ScriptableObjects or plain data**, loadable in tests without scenes.
6. **SDKs behind interfaces** with fakes (ads always reward, IAP always succeeds or fails on demand, analytics records events to a list).
7. **Save data as a plain serializable model** with a version number and migration functions you can test.

## Test layers

| Layer | Tool | Speed | What it catches |
|---|---|---|---|
| Unit | EditMode tests (Unity Test Framework / NUnit) | ms | Rule bugs, math, edge cases, save migration |
| Simulation | EditMode test running thousands of seeded games with a bot policy | seconds | Balance: win rates, economy inflation, softlocks |
| Integration | PlayMode tests loading a scene, or playing the whole app (`unity-headless-check`) | seconds–minutes | Wiring, prefabs, scene flow |
| Soak | Bot playing a dev build on device for 30–60 min | minutes | Leaks, heat, rare crashes |

**Rules tests in seconds:** `reference/Rules.csproj` runs rules and their tests with plain `dotnet test`, without Unity. Use the same way for balance runs and for measuring garbage (`GC.GetAllocatedBytesForCurrentThread` around a tick). Before you hand over, build it once with `-p:Api=netstandard2.1`: .NET 8 accepts calls that don't compile in Unity.

**Do the tests catch anything?** Break a rule on purpose (flip a comparison, drop a condition, return early) and see whether a test fails. Ten such breaks take a few minutes and show what is not covered. A test for a fix must fail without the fix.

**Saves:** a test that reopens the game must go through the real save format. Handing the same object to a new game proves nothing. Open old saves with a changed config too: more slots, another board size, a renamed item.

**Empty assemblies don't exist.** Unity compiles an asmdef only if its folder has at least one `.cs` file. An empty test assembly never shows in the Test Runner, and an empty runtime assembly can't be referenced by a test. Give every new test assembly one real test from day one (for example a check that its package's asmdef references follow the layer rule) instead of an `Assert.Pass()` placeholder.

## Bot policies

Write at least three: **random** (finds crashes and softlocks), **greedy** (a very good player) and **lazy** (a normal one: an action every 2 to 4 s, misses half of what is possible, plays 5 to 10 minutes, then short visits). Add one that **cheats**: taps everything in turn without reading, at the fastest speed the rules allow. If it gets the best rating, the rules need a brake. Watch the bots themselves: one that stops with moves left spoils every number. A robot can't see, so a searching game needs a model instead: the time to find a thing grows as it gets smaller, fainter, more covered and less like its picture on the list. Keep it in one function, call its results estimates, and correct it with the first real times the game logs. For difficulty, also add a **weak** one (every 4 to 5 s, random moves, never plans), let the simulator read the game's real assets, and snapshot the rules while others edit them. When targets for two players conflict, meet the lazy one's and report what the weak one gets. Compare win rate by level across policies; a level that greedy can't beat is a spike.

## Adding to an existing project

Don't rewrite. When touching a system, extract its rules into a plain class, cover it with tests, and leave the MonoBehaviour as a thin shell. Log the extracted systems in `DECISIONS.md`.

## Output

Tests in `Assets/Tests/EditMode/` and `Assets/Tests/PlayMode/` with their own asmdefs (or each package's `Tests/Editor/` in a package-per-module project), plus a short note on how to run them (Test Runner window, or `-runTests -testPlatform EditMode` in batch mode, or `unity:unity-cli` if installed).
