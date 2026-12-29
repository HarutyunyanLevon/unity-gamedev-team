"""Writes Unity prefabs and ScriptableObjects as YAML without the Editor. Import it: the example is in SKILL.md.
Components are copied from files that Unity wrote itself (`take`), so every field of this Unity version is there; you change values by name."""
import hashlib, json, os, re, struct
from pathlib import Path

TOP = '%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n'
HEAD = ''.join(f'  {k}: {v}\n' for k, v in (('m_ObjectHideFlags', 0), ('m_CorrespondingSourceObject', '{fileID: 0}'), ('m_PrefabInstance', '{fileID: 0}'), ('m_PrefabAsset', '{fileID: 0}')))
KIND = {'.png': (21300000, 3), '.wav': (8300000, 3), '.ogg': (8300000, 3), '.mp3': (8300000, 3), '.asset': (11400000, 2), '.mat': (2100000, 2), '.cs': (11500000, 3)}
md5 = lambda s: hashlib.md5(s.encode()).hexdigest()

def docs(text):
    """{file id: (class number, body)} of a scene, prefab or asset."""
    return {m[2]: (int(m[1]), m[3]) for m in re.finditer(r'^--- !u!(\d+) &(-?\d+)[^\n]*\n(.*?)(?=^--- |\Z)', text, re.M | re.S)}

class Raw(str):
    """Text that goes into the file as it is."""

def num(v): return str(int(v)) if isinstance(v, (bool, int)) else '%.8g' % v

def value(v, pad='  '):
    """A value after its `name:`. (x, y) and (x, y, z) are vectors, (r, g, b, a) a colour; other shapes as Raw or dict."""
    if v is None: return ' {fileID: 0}'
    if isinstance(v, Raw): return ' ' + v
    if isinstance(v, (Node, Comp, Place)): return f' {{fileID: {v.id}}}'
    if isinstance(v, (bool, int, float)): return ' ' + num(v)
    if isinstance(v, str): return ' ' + json.dumps(v, ensure_ascii=False) if v else ' '
    if isinstance(v, tuple): return ' {' + ', '.join(f'{k}: {num(x)}' for k, x in zip('rgba' if len(v) == 4 else 'xyz', v)) + '}'
    if isinstance(v, dict): return ''.join(f'\n{pad}  {k}:{value(x, pad + "  ")}' for k, x in v.items())
    if not v: return ' []'
    if all(type(x) is int for x in v): return ' ' + struct.pack(f'<{len(v)}i', *v).hex() + 'i'  # 'i': Unity 6.6 writes the letter, look at a file of yours
    return ''.join(f'\n{pad}-{value(x, pad).replace(chr(10) + pad + "  ", " ", 1) if isinstance(x, dict) else value(x, pad + "  ")}' for x in v)

class Comp:
    def __init__(self, name, number, body): self.name, self.number, self.body, self.id = name, number, body, 0
    def set(self, **fields):
        self.fields = {**getattr(self, 'fields', {}), **fields}; return self
    def text(self, owner):
        body = self.body
        for k, v in {'m_GameObject': owner, **getattr(self, 'fields', {})}.items():
            line, old = f'  {k}:{value(v)}\n', re.compile(rf'^  {re.escape(k)}:.*\n(?:(?:    |  - ).*\n)*', re.M)
            assert old.search(body) or k[:2] != 'm_', f'{self.name} has no {k}'
            body = old.sub(lambda _: line, body, count=1) if old.search(body) else body + line
        return f'--- !u!{self.number} &{self.id}\n{body}'

class Place:
    """The RectTransform or Transform of a Node: node.place."""
    id = 0

class Node:
    """One GameObject. With size it stands on a canvas (RectTransform), with size=None in the world (at = x, y, z)."""
    def __init__(self, name, size=(0, 0), at=(0, 0), lo=(.5, .5), hi=None, pivot=(.5, .5), scale=1, on=True, comps=(), kids=()):
        self.name, self.size, self.at, self.lo, self.hi, self.pivot, self.scale, self.on = name, size, at, lo, hi or lo, pivot, scale, on
        self.comps, self.kids, self.place, self.id = list(comps), list(kids), Place(), 0
    def comp(self, name): return next(c for c in self.comps if c.name == name)
    def number(self, path, seen):
        path += '/' + self.name; assert path not in seen, f'two children with one name: {path}'; seen.add(path)
        fid = lambda s: int(md5(path + s)[:15], 16) + 1  # from the path, so that they stay the same
        self.id, self.place.id = fid('#'), fid('#place')
        for i, c in enumerate(self.comps): c.id = fid(f'#{c.name}{sum(x.name == c.name for x in self.comps[:i])}')
        for k in self.kids: k.number(path, seen)
    def text(self, father=None):
        ui, one = self.size is not None, (self.scale,) * 3
        out = f'--- !u!1 &{self.id}\nGameObject:\n{HEAD}  serializedVersion: 6\n  m_Component:\n' + ''.join(f'  - component: {{fileID: {c.id}}}\n' for c in [self.place, *self.comps])
        out += f'  m_Layer: {5 if ui else 0}\n  m_Name: {self.name}\n  m_TagString: Untagged\n  m_Icon: {{fileID: 0}}\n  m_NavMeshLayer: 0\n  m_StaticEditorFlags: 0\n  m_IsActive: {int(self.on)}\n'
        fields = dict(m_GameObject=self, m_LocalRotation=Raw('{x: 0, y: 0, z: 0, w: 1}'), m_LocalPosition=(0, 0, 0) if ui else (*self.at, 0)[:3], m_LocalScale=one, m_ConstrainProportionsScale=0,
                      m_Children=[k.place for k in self.kids], m_Father=father, m_LocalEulerAnglesHint=(0, 0, 0))
        if ui: fields.update(m_AnchorMin=self.lo, m_AnchorMax=self.hi, m_AnchoredPosition=self.at, m_SizeDelta=self.size, m_Pivot=self.pivot)
        out += f'--- !u!{224 if ui else 4} &{self.place.id}\n{"RectTransform" if ui else "Transform"}:\n{HEAD}' + ''.join(f'  {k}:{value(v).replace(chr(10) + "    ", chr(10) + "  ")}\n' for k, v in fields.items())
        return out + ''.join(c.text(self) for c in self.comps) + ''.join(k.text(self.place) for k in self.kids)

class Project:
    """`out` = write there instead of into the project, for a first look."""
    def __init__(self, root, out=None):
        self.root, self.out, self.paths, self.guids, self.samples = Path(root), Path(out or root), {}, {}, {}
        for base in ('Library/PackageCache', 'Packages', 'Assets'):
            for d, _, files in os.walk(self.root / base):
                for f in files:
                    if f.endswith('.meta') and (m := re.search(r'^guid: (\w+)', Path(d, f).read_text('utf8', 'ignore'), re.M)):
                        p = Path(d, f[:-5]).relative_to(self.root).as_posix(); self.paths[m[1]], self.guids[p] = p, m[1]
    def read(self, path): return next(b / path for b in (self.out, self.root) if (b / path).exists()).read_text('utf8')
    def guid(self, path): return self.guids.get(path) or md5(self.root.name + ':' + path)
    def ref(self, path):
        assert path in self.guids or (self.out / path).exists(), f'no {path}'
        return Raw('{fileID: %d, guid: %s, type: %d}' % (KIND[Path(path).suffix][0], self.guid(path), KIND[Path(path).suffix][1]))
    def learn(self, *files):
        """Remembers one component of each kind from prefabs or scenes that Unity wrote."""
        for f in files:
            for number, body in docs(self.read(f)).values():
                m = re.search(r'm_Script: \{fileID: 11500000, guid: (\w+)', body); name = Path(self.paths.get(m[1], '?')).stem if m else body.split(':')[0]
                if number not in (1, 4, 224): self.samples.setdefault(name, (number, body))
        return self
    def take(self, name, **fields): return Comp(name, *self.samples[name]).set(**fields)
    def script(self, path, **fields):
        """One of the project's own components. Fields you leave out keep the defaults of the code."""
        return Comp(Path(path).stem, 114, f'MonoBehaviour:\n{HEAD}  m_GameObject: {{fileID: 0}}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n  m_Script: {self.ref(path)}\n  m_Name: \n  m_EditorClassIdentifier: \n').set(**fields)
    def write(self, path, text):
        """Refuses a file that somebody changed since this tool wrote it: work done in the Inspector would be lost."""
        book = self.out / 'Temp/uyaml.json'; known = json.loads(book.read_text()) if book.exists() else {}; f = self.out / path
        assert not f.exists() or known.get(path) == md5(f.read_text('utf8')), f'{path} was not written by this tool or was edited since: change it by hand'
        f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text, 'utf8', newline='\n')
        book.parent.mkdir(exist_ok=True); book.write_text(json.dumps({**known, path: md5(text)}))
    def meta(self, path, like=None):
        """A .meta for a new file or folder, with the import settings of `like` (default: any file of its kind; name one for pictures and sounds)."""
        if path in self.guids: return
        kind = Path(path).suffix; like = like or next(p for p in self.guids if p.startswith('Assets/') and Path(p).suffix == kind and kind not in ('.png', '.wav', '.ogg', '.mp3'))
        self.guids[path] = guid = self.guid(path); self.paths[guid] = path
        (self.out / path).parent.mkdir(parents=True, exist_ok=True)
        (self.out / (path + '.meta')).write_text(re.sub(r'^guid: \w+', 'guid: ' + guid, self.read(like + '.meta'), count=1, flags=re.M), 'utf8', newline='\n')
    def prefab(self, path, root):
        root.number(path, set()); self.write(path, TOP + root.text()); self.meta(path)
    def asset(self, path, script, **fields):
        """A ScriptableObject."""
        c = self.script(script, m_Name=Path(path).stem, **fields); c.id = 11400000; self.write(path, TOP + c.text(None)); self.meta(path)
