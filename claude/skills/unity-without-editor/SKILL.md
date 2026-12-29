---
name: unity-without-editor
description: Use when Unity may not or cannot run - to write scenes, prefabs, ScriptableObjects and .meta files as text, to check them for broken links, to compile every assembly alone, and to draw a preview of a window. Also after any hand edit or merge of Unity files, and when several agents build parts at once while only one may start Unity.
---

# Unity without the Editor

Prefabs, scenes and assets are text. Written from Unity's own examples and checked, they open at the first try. The first start of Unity then only confirms.

**Worth it** for many windows or config assets of one kind, for agents that may not start Unity, for a merge or a hand edit that must be checked. **Not worth it** for one or two prefabs while the Editor is open to you, for animator controllers, timelines, shader graphs, particle systems and tilemaps, and for anything whose look depends on play. Make those in the Editor.

The tools are in `reference/` (Python 3, `preview.py` also needs Pillow). They read the project's `Library`, so Unity must have opened it once.

```bash
python asm.py <project> <Unity>/Editor <empty folder> [player]     # every asmdef alone: real errors and missing references
python check.py <project> [file or folder ...]                     # metas, guids, ids, serialized fields against the code
python preview.py <project> <prefab or scene> out.png 1080x2400    # a window roughly as Unity draws it
```

Without a folder `check.py` looks only at files that git shows as changed; name `Assets` for all. Run it like that after every pull too: a commit in which `.meta` files got new guids silences sounds and empties pictures without one error in the log.

Run `asm.py` as Editor and as player. Run all three before you hand over.

## Writing

```python
from uyaml import Project, Node
p = Project('C:/Game', out='C:/scratch').learn('Assets/UI/Windows/SomeWindow.prefab')   # drop `out` when the preview is right
def picture(name, sprite, size, at=(0, 0), **fields):
    return Node(name, size, at, comps=[p.take('CanvasRenderer'), p.take('Image', m_Sprite=p.ref(sprite), **fields)])
back = picture('Back', 'Assets/UI/Art/panel.png', (900, 560), m_Type=1)
root = Node('AskWindow', lo=(0, 0), hi=(1, 1), kids=[back])
root.comps = [p.script('Assets/UI/AskWindow.cs', _back=back.comp('Image'), _panel=back.place)]
p.prefab('Assets/UI/Windows/AskWindow.prefab', root)
p.asset('Assets/Game/Config/Look.asset', 'Assets/Game/LookAsset.cs', Speed=1.5, Names=['a', 'b'])
```

- `learn` takes one component of each kind from files that Unity wrote. Never type a component from memory: field names change between versions.
- File ids and guids come from paths, so a second run gives the same file. Names of siblings must differ.
- New scripts and folders need a `.meta` too: `p.meta(path)`. Pictures: `unity.js` in `code-made-assets`.
- Scenes: write the new part as a prefab and add one instance of it, or change single values by hand. Never write a whole scene anew that people work in.
- Addressables entries and sprite atlases are text as well. Copy an entry, change guid and address, and check.

**A generator runs once.** As soon as somebody changed the file in the Inspector, a second run would erase that work. `uyaml.py` refuses files that are not as it wrote them: then change values by hand. Its notes are in the project's `Temp`, so it refuses after Unity closed too. Don't get around it, and don't commit the generator.

## What this does not prove

That Unity imports it, that layout code at the start does what you think, that anything works in play. Say "not opened in Unity" in the report, and let whoever runs Unity do `unity-headless-check` next. Unity adds missing fields when it saves: that diff is harmless.

## Output

The files, what the three tools printed, the previews you looked at, and what only Unity can tell.
