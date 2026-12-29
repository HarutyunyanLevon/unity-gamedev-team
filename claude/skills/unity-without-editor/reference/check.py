"""Finds broken links in Unity files without the Editor: metas, guids, local ids, and serialized fields against the C# code.
   python check.py <project> [file or folder ...]     without names: what git shows as changed
"only in the code" is harmless when the code's default is meant: Unity fills it in. "only in the asset" is a value that nothing reads any more.
`python check.py test` checks the parser itself."""
import re, subprocess, sys
from pathlib import Path
from uyaml import Project, docs

OWN = set('m_ObjectHideFlags m_CorrespondingSourceObject m_PrefabInstance m_PrefabAsset m_GameObject m_Enabled m_EditorHideFlags m_Script m_Name m_EditorClassIdentifier serializedVersion references'.split())
ROOTS = {'MonoBehaviour', 'ScriptableObject', 'Object'}
UNSAVED = r'(?:System\.)?(?:Action|Func|Dictionary|HashSet|Queue|Stack|IReadOnly\w+|IEnumer\w+|Task|object)\b'  # types that Unity never writes

def cut(s):
    """Empties the outermost brackets: f(a, (b)) -> f(). Generic arguments go: List<int> -> List."""
    out, depth = '', 0
    for ch in s:
        if ch in ')]}': depth -= 1
        if not depth: out += ch
        if ch in '([{': depth += 1
    while (shorter := re.sub(r'<[^<>;=]+>', '', out)) != out: out = shorter
    return out

def fields(code, name):
    """(serialized fields of this class alone, its base class or None)"""
    code = re.sub(r'"(?:\\.|[^"\\\n])*"', '""', code); code = re.sub(r"'(?:\\.|[^'\\])'", "''", code); code = re.sub(r'//.*|/\*.*?\*/|^\s*#.*', '', code, flags=re.M)
    m = re.search(rf'class {name}\b(?:<[^>]*>)?\s*(?::\s*([\w.]+))?[^{{]*\{{', code)
    if not m: return None, None
    depth, body, i = 1, '', m.end()
    while depth and i < len(code):  # the class's own level: what stands in inner braces goes
        ch = code[i]; i += 1
        if ch == '{': depth += 1
        if ch == '}':
            depth -= 1
            if depth == 1: body += '{}' if '=' in cut(body[body.rfind(';') + 1:]) else '{};'  # {}; = a property, method or type
        elif depth == 1: body += ch
    found = set()
    for part in body.split(';'):
        tags = ''
        part = part.strip()
        while part.startswith('['):
            end = depth = 0
            for end, ch in enumerate(part):
                depth += (ch == '[') - (ch == ']')
                if not depth: break
            tags, part = tags + part[:end + 1], part[end + 1:].strip()
        part = cut(part)
        if part.endswith('{}') and '=' not in part:
            if 'field:' not in tags: continue
            part = part[:-2].strip()
        if m2 := re.match(r'((?:(?:public|private|protected|internal|new|volatile|static|const|readonly|event|abstract|virtual|override|sealed|delegate|class|struct|enum|interface|record|partial|unsafe)\s+)*)([\w.<>\[\]?]+)\s+(\w[^()]*?|\w+\s*=.*)$', part, re.S):
            mods, kind, names = m2[1].split(), m2[2], m2[3]
            if set(mods) & {'static', 'const', 'readonly', 'event', 'abstract', 'delegate', 'class', 'struct', 'enum', 'interface', 'record'} or 'NonSerialized' in tags or re.match(UNSAVED, kind): continue
            if '=>' in names.split('=')[0] + '=' + names.partition('=')[2][:1]: continue
            if 'field:' in tags and 'SerializeField' in tags: found.add(f'<{re.match(r"\w+", names)[0]}>k__BackingField')
            elif 'SerializeField' in tags or 'SerializeReference' in tags or 'public' in mods: found |= {re.match(r'\w+', x.strip())[0] for x in names.split(',') if re.match(r'\w+', x.strip())}
    return found, m[1] and m[1].split('.')[-1]

def main(root, names):
    p = Project(root); bad = []; say = lambda *a: bad.append(' '.join(map(str, a)))
    scripts = {Path(f).stem: f for f in p.guids if f.startswith('Assets/') and f.endswith('.cs')}
    def wanted(name, code=None):
        """All fields with those of the base classes; False if a base class is outside the project."""
        if code is None: code = p.read(scripts[name])
        mine, base = fields(code, name)
        if mine is None: return None, False
        if base in ROOTS or not base: return mine, True
        if base not in scripts: return mine, False
        more, whole = wanted(base); return mine | (more or set()), whole
    seen = {}
    for m in sorted((p.root / 'Assets').rglob('*.meta')):
        f = m.relative_to(p.root).as_posix()[:-5]; g = re.search(r'^guid: (\w+)', m.read_text('utf8'), re.M)
        if not g: say('no guid in', f + '.meta'); continue
        if g[1] in seen: say('one guid for two files:', f, seen[g[1]])
        seen[g[1]] = f
    if names: files = [q for n in names for q in ([p.root / n] if (p.root / n).is_file() else (p.root / n).rglob('*'))]
    else: files = [p.root / l for l in subprocess.run(['git', '-C', root, '-c', 'core.quotePath=false', 'ls-files', '-mo', '--exclude-standard'], capture_output=True, text=True, encoding='utf8').stdout.splitlines()]
    files = [f for f in files if f.is_file()]
    for f in files:
        name = f.relative_to(p.root).as_posix()
        if name.startswith('Assets/'):
            if f.suffix == '.meta' and not f.with_suffix('').exists(): say('meta without its file:', name)
            if f.suffix != '.meta' and not Path(f'{f}.meta').exists(): say('no meta:', name)
        if f.suffix not in ('.unity', '.prefab', '.asset', '.mat', '.controller', '.anim', '.overrideController', '.playable', '.spriteatlasv2'): continue
        text = f.read_text('utf8', 'replace')
        if not text.startswith('%YAML'): continue
        for fid, g in set(re.findall(r'fileID: (-?\d+),\s+guid: (\w{32})', text)):
            if g.startswith('0000000000000000'): continue
            if g not in p.paths: say('unknown guid', g, 'in', name)
            elif not (p.root / p.paths[g]).exists(): say('gone:', p.paths[g], 'in', name)
            elif fid == '11400000' and not p.paths[g].endswith(('.asset', '.playable', '.shadergraph')): say('not an asset:', p.paths[g], 'in', name)
        heads = re.findall(r'^--- !u!\d+ &(-?\d+)', text, re.M)
        if len(heads) > len(set(heads)): say('one id twice in', name)
        for i in set(re.findall(r'\{fileID: (-?\d+)\}', text)) - set(heads) - {'0'}: say('unknown id', i, 'in', name)
        for i, (_, body) in docs(text).items():
            s = re.search(r'm_Script: \{fileID: 11500000,\s+guid: (\w+)', body); path = p.paths.get(s[1], '') if s else ''
            if not path.startswith('Assets/') or re.search(rf'^--- !u!\d+ &{i} stripped', text, re.M): continue
            want, whole = wanted(Path(path).stem, p.read(path))
            if want is None: say('no class', Path(path).stem, 'in', path); continue
            have = set(re.findall(r'^  ([<\w][\w<>]*):', body, re.M)) - OWN
            if whole and have - want: say('only in the asset:', name, Path(path).stem, sorted(have - want))
            if want - have: say('only in the code:', name, Path(path).stem, sorted(want - have))
    print(*sorted(set(bad)), f'{len(files)} files, {len(set(bad))} problems', sep='\n'); return bool(bad)

def test():
    code = '''public class A : B { public int X = 1, Y; [SerializeField, Tooltip("a; b, [c]")] float _z = .5f; [SerializeField] [Range(0, 1)] int[] _list = { 1, 2 };
      int _no; public static int No2; public int No3 => 4; public int No4 { get; set; } = 5; public Dictionary<int, List<int>> No9; public Gesture Press = new(.2f, size: [(0, 1), (1, 2)], turn: [(0, 0)]); [field: SerializeField] public int Shown { get; private set; }
      [Serializable] public class Row { public int Inner; } public event Action No5; [NonSerialized] public int No6; void F(int a = 1) { int b = 2; } public List<Row> Rows = new() { new Row { Inner = 1 } };
      public System.Action No7; [SerializeField] Vector2 _at = new(1, 2), _to = new Vector2(3, 4); public Func<int, int> No8 = x => { return x; }; public bool Last; }'''
    assert fields(code, 'A') == ({'X', 'Y', '_z', '_list', '<Shown>k__BackingField', 'Rows', 'Press', '_at', '_to', 'Last'}, 'B'), fields(code, 'A')
    print('ok')

if __name__ == '__main__': sys.exit(test() if sys.argv[1:] == ['test'] else main(sys.argv[1], sys.argv[2:]))
