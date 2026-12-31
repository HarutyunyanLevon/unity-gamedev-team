---
name: unity-headless-check
description: Use to verify Unity work without a person at the Editor - batch-mode compile and tests, a PlayMode test that plays the whole app, screenshots of every screen that you then look at, and an Android build on an emulator. Use after building or changing scenes, prefabs, UI or game flow, and before saying that something works.
---

# Unity Headless Check

"It compiles" says nothing about a scene. This is how to see the game run when nobody is there to press Play. Batch mode can't open a project twice, so when the owner's Editor has it open, work on a copy.

`reference/unity.sh` does the starting, waiting and reading of results:

```bash
unity.sh copy   <project> <copy>             # a clone plus the Library, so the first start is quick
unity.sh test   <copy> EditMode PlayMode     # counts, and the message of each failed test
unity.sh method <copy> Builder.Android       # an editor method, such as a build
```

Keep the copy for the whole piece of work, commit and push from it, and never sync by copying files into the owner's folder. Give long runs to the background.

**Several copies at once** halve a long test run: `FILTER='Shop|Hub' unity.sh test <copy 1> PlayMode & FILTER='Level' unity.sh test <copy 2> PlayMode & wait`. Each takes several GB of memory, so start with two. A new test that no filter names never runs, and nobody notices: add up the counts of the parts and compare them with one run without a filter.

**Between copies**: before you merge or check out a branch from another local copy, copy its `.git/lfs/objects` over as well, or pictures that were never pushed arrive as small text files. When a picture or prefab looks old after a pull, its import is stale: run an editor method with `AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate | ImportAssetOptions.ImportRecursive)`.

## 1. Cheap first

| Check | How | Time |
|---|---|---|
| Rules without Unity | If the rules asmdef has `noEngineReferences`, compile it and its tests with a small `.csproj` outside the project and run `dotnet test` | seconds |
| All code compiles, and no prefab, scene or `.meta` has a broken link | `asm.py` and `check.py` of `unity-without-editor`. For agents that may not start Unity, and before every start | seconds |
| Shaders | an editor method that renders the material to a picture, and `ShaderUtil` / `ShaderData.Pass.CompileVariant` for GLES3 and Vulkan. Unity shows no shader error in a normal test run | a minute |
| Compile | `Unity -batchmode -nographics -quit -projectPath <p> -logFile <log>`, then search the log for `error CS` | under a minute |
| EditMode tests | `-batchmode -nographics -runTests -testPlatform EditMode -testResults <xml>` | minutes |
| Whole app | PlayMode test, below | about a minute |

- Never pass `-quit` together with `-runTests`: the Editor may quit before the tests run.
- Give every run a time limit, but not a short one: a hung Editor writes nothing, and neither does a healthy EditMode run for up to ten minutes.
- Build test projects by themselves too. One wrong call in any test assembly, also another game's, stops every run, and Unity's NUnit (3.5) lacks calls that newer ones have (`AnyOf`). It also compares lists inside a tuple by reference: assert each list by itself.
- After a run look at `git status`: Unity rewrites settings files (`ProjectSettings`, the URP assets) on its own. Put them back, don't commit them.
- Check first that no Editor has the project open, and stop only an Editor that you started.

## 2. Play the whole app in one PlayMode test

Start at the boot scene and press the real buttons (`button.onClick.Invoke()`): hub, every window, start a level, make moves, use boosters, lose, continue, win, collect, back to the hub. Reach the end states with the game's cheats. Unexpected errors in the log fail the test on their own, which is most of its value.

- **Silent**: `AudioListener.volume = 0` in `SetUp`, put back in `TearDown`. The run is on somebody's own machine. Emulators start with `-no-audio`.
- Wait for a condition with a time limit, never for a fixed time alone.
- **Tests stay green with broken pictures.** Let one test compare a few drawn pieces with their sprites, and look at fresh pictures after every change of drawing, material or batching.
- **Swipe with a finger, not with code.** Setting `verticalNormalizedPosition` passes even when the list has nothing under the finger that takes touches. Send real input for every list, page and drag once.
- Android's back gesture is down and up in one frame, often the first key of a keyboard that was not there before: test exactly that. An `InputAction` catches it, `Keyboard.current.escapeKey.wasPressedThisFrame` does not.
- Tap the middle of what is drawn, never an edge between two things: rounding decides there, and the test fails now and then.
- Give the test a save folder of its own (one static `Folder` that all save code uses, set to `<project>/Temp/TestSave` in `SetUp`). Never move the owner's save aside: all copies of a project share one `persistentDataPath`, and two runs at once lose it.
- A project that sets `EditorSceneManager.playModeStartScene` must clear it when the active scene's name starts with `InitTestScene` (listen to `sceneSaved`). Otherwise the test runner never starts and the run hangs without a message.

## 3. Take screenshots, then look at them

`ScreenCapture` gives nothing in batch mode. Instead, and without `-nographics`:

1. Set `Camera.main.targetTexture` to a `RenderTexture` of the size you want.
2. Switch the root overlay canvases to `ScreenSpaceCamera` with that camera for the shot.
3. `Canvas.ForceUpdateCanvases()`, `camera.Render()`, `ReadPixels`, save as PNG, and put everything back.

Shoot each screen in 1080x1920, 1080x2400 and 1536x2048. **The layout must have run at that size**: code that places things in `Update` or by `Screen.height` knows nothing of a larger texture, and the picture lies. Call its layout method in the helper, or set the real size and wait two frames, and check once that a tall picture differs where it should. Put the pictures on one contact sheet and open it. A cut-off run leaves `Assets/InitTestScene*.unity` behind: delete it. Delete pictures from before the last change, or somebody judges those. Look for clipped or overlapping things, empty bars that still show a sliver, text that is wrong for the state, and tutorials that cover what they explain.

The shot changes the canvases and the screen's size: the helper that taps waits a frame before it works out a screen position (without it, a tap lands beside its target now and then), and take every picture through the same helper, or it shows the small test window instead of a phone.

File names that differ only in upper and lower case overwrite each other on Windows.

Shoot one screen at several moments (0.1, 0.5, 2, 4 s) when something looks wrong once.

## 4. Building scenes and prefabs from code

A one-off editor script is a good way to make the first version of many prefabs; without Unity, use `unity-without-editor`. Then:

- Check by reflection that every serialized reference of the project's own components is set, and fail if not.
- Opening a scene in `Single` mode destroys assets that only local variables hold. Create scenes additively, save and close them.
- Delete the script before committing. If it stays, somebody will run it over later work done in the Inspector.

## 5. Then run a real build

In the Editor, Addressables load straight from the asset database and nothing is stripped, so a broken build still passes everything above. Make a development build once per stage at least, and play a level in it.

**Building for Android**

- Set the target SDK to a number. On automatic, Unity asks `sdkmanager` for it, which can fail.
- `sdkmanager.bat` breaks when Unity is installed under a path with brackets, such as `Program Files (x86)`. Start `Unity.exe` through a directory junction without brackets, or install Unity elsewhere.
- A failed SDK tool dumps all environment variables into the build log. Search the log for the lines you need; never print that part.

**On an emulator**

- Use your own temporary virtual device (`ANDROID_AVD_HOME` in a scratch folder), not the owner's: theirs may be full, and its apps are not yours to remove.
- An x86_64 image from Android 11 on also runs ARM64 builds. A development build can crash in the emulator's Vulkan driver (`vulkan.ranchu.so`); start it with OpenGL: `adb shell "am start -n <package>/com.unity3d.player.UnityPlayerGameActivity -e unity -force-gles31"`.
- Turn on a notch before you start the game: `adb shell cmd overlay enable com.android.internal.display.cutout.emulation.tall`. Turn off Android's full screen notice: `adb shell settings put secure immersive_mode_confirmations confirmed`.
- Look at states that a fresh save never shows: a timer beside a number, no lives, long numbers. That is where labels collide.
- Close the app in the middle of a level and start it again: does it go on there?
- The first story lines and tips are often longer than in the test's sizes: read them all.
- If adb reports "daemon not running" or "offline" again and again, another adb version (the open Editor's) fights over the port: set `ANDROID_ADB_SERVER_PORT=5038` for yours.
- `adb exec-out screencap -p` takes the picture, `adb shell input tap` and `input swipe` play.
- Search `adb logcat -s Unity` for `E Unity`. **"Could not produce class with ID n"** means an engine component was left out of the build. If Addressables' `link.xml` lists it, look up its module in `<Unity>/Editor/Data/PlaybackEngines/AndroidPlayer/modules.asset`: every module it depends on must be allowed by the packages in the manifest. For example, `SpriteMask` needs `com.unity.modules.tilemap`, and nothing warns you in the Editor.

## What this does not prove

An emulator shows that the build works. Frame rate, heat, touch feel, vibration and the safe area of real models need a phone (`mobile-device-check`, `unity-profiling`). Say which of these you did not check.

## Output

Which runs passed with their counts, the contact sheet, what you saw in it, and what is still unverified.
