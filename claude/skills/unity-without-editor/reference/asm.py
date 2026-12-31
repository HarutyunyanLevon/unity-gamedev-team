"""Compiles every asmdef under Assets by itself against Unity's DLLs, without starting Unity: real errors, and asmdef borders.
   python asm.py <project> <Unity's Editor folder> <empty folder for output> [player]
player = as a player build: no editor code, no tests. The project's Library must exist. A new assembly or package needs one start of Unity first.
shortcut: the defines are fixed below and versionDefines are not read, add yours when code hides behind them."""
import json, os, re, subprocess, sys
from pathlib import Path

project, unity, out, player = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4:] == ['player']
DEFINES = 'UNITY_ANDROID;ENABLE_INPUT_SYSTEM;UNITY_INCLUDE_TESTS' + ('' if player else ';UNITY_EDITOR;DEVELOPMENT_BUILD')
read = lambda f: json.loads(f.read_text('utf-8-sig'))
if out.exists() and any(out.iterdir()): sys.exit(f'{out} is not empty')

defs = {read(f)['name']: (f.parent, read(f)) for f in (project / 'Assets').rglob('*.asmdef')}
ids = {re.search(r'guid: (\w+)', Path(f'{d}/{next(d.glob("*.asmdef")).name}.meta').read_text())[1]: n for n, (d, _) in defs.items()}
name = lambda r: ids.get(r[5:], r) if r.startswith('GUID:') else r
extra = {}  # folders that an .asmref adds to an assembly
for f in (project / 'Assets').rglob('*.asmref'): extra.setdefault(name(read(f)['reference']), []).append(f.parent)
borders = [d for d, _ in defs.values()] + [d for ds in extra.values() for d in ds]
if player: defs = {n: (d, j) for n, (d, j) in defs.items() if j.get('includePlatforms') != ['Editor'] and 'UNITY_INCLUDE_TESTS' not in j.get('defineConstraints', [])}

for n, (folder, j) in defs.items():
    refs = [name(r) for r in j.get('references', [])]
    items = [f'<ProjectReference Include="../{r}/{r}.csproj"/>' if r in defs else f'<Reference Include="{project}/Library/ScriptAssemblies/{r}.dll"/>' for r in refs]
    if not j.get('noEngineReferences'): items += [f'<Reference Include="{unity}/Data/Managed/UnityEngine/Unity{k}*.dll"/>' for k in ('Engine', *([] if player else ['Editor']))]
    for dll in j.get('precompiledReferences', []):
        items += [f'<Reference Include="{f}"/>' for f in [*(project / 'Assets').rglob(dll), *(project / 'Library/PackageCache').rglob(dll)][:1]]
    for d in [folder, *extra.get(n, [])]:
        items.append(f'<Compile Include="{d}/**/*.cs" Exclude="{";".join(f"{b}/**" for b in borders if b != d and d in b.parents)}"/>')
    (out / n).mkdir(parents=True)
    (out / n / f'{n}.csproj').write_text(f'''<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>netstandard2.1</TargetFramework><LangVersion>12</LangVersion><EnableDefaultCompileItems>false</EnableDefaultCompileItems>
<GenerateAssemblyInfo>false</GenerateAssemblyInfo><AllowUnsafeBlocks>true</AllowUnsafeBlocks><DisableTransitiveProjectReferences>true</DisableTransitiveProjectReferences><DefineConstants>{DEFINES}</DefineConstants>
<NoWarn>8632;4014;0169;0649;0414;1701;1702;MSB3277;MSB3243</NoWarn></PropertyGroup><ItemGroup>{"".join(items)}</ItemGroup></Project>''')
(out / 'all.proj').write_text('<Project DefaultTargets="Build"><ItemGroup><P Include="*/*.csproj"/></ItemGroup>' + ''.join(f'<Target Name="{t}"><MSBuild Projects="@(P)" Targets="{t}" BuildInParallel="{t == 'Build'}" ContinueOnError="ErrorAndContinue"/></Target>' for t in ('Restore', 'Build')) + '</Project>')
env = os.environ | {'NUGET_SCRATCH': str((out / 'nuget').resolve())}  # own folder, and one restore at a time (above): else now and then "file already exists"
log = subprocess.run(['dotnet', 'build', str(out / 'all.proj'), '-v', 'q', '--nologo'], capture_output=True, text=True, env=env).stdout
lines = {l.strip() for l in log.splitlines() if ' error ' in l or (' warning ' in l and 'Assets' in l)}
bad = 0
for n in defs:
    mine = sorted(l for l in lines if f'[{out.resolve() / n / n}.csproj' in l); failed = any(' error ' in l for l in mine) or not [*(out / n / 'bin').rglob(f'{n}.dll')]; bad += failed
    print('FAIL' if failed else 'ok  ', n, *(f'\n    {l[:300]}' for l in mine[:8]), sep=' ')
other = [l for l in lines if ' error ' in l and '.csproj' not in l]
print(f'{len(defs)} assemblies, {bad} failed', *other[:5], sep='\n'); sys.exit(bool(bad or other))
