#!/usr/bin/env bash
# Runs Unity without a person at the Editor (Git Bash, macOS, Linux). Needs python3 or python.
#   unity.sh copy   <project> <copy>            copy of a project whose Editor is open: a clone, plus its Library
#   unity.sh test   <copy> EditMode|PlayMode... results of each run, failed tests with their message
#   unity.sh method <copy> Class.Method         an editor method, such as a build
# FILTER = only tests whose full name matches, such as FILTER=HiddenTest
# UNITY = path of the Unity program. Without it, the version the project names is searched where Unity Hub installs.
set -uo pipefail
cmd="${1:?copy, test or method}"; project="${2:?project folder}"; shift 2
native() { if command -v cygpath >/dev/null; then cygpath -m "$1"; else echo "$1"; fi; }
py="$(command -v python3 || command -v python)"

find_unity() {
  [ -n "${UNITY:-}" ] && { echo "$UNITY"; return; }
  local v; v="$(sed -n 's/^m_EditorVersion: //p' "$project/ProjectSettings/ProjectVersion.txt" | tr -d '\r')"
  # The folder chosen in Unity Hub, if it is not the usual one
  local other; other="$("$py" -c 'import json,sys; print(json.load(open(sys.argv[1])))' "$(native "${APPDATA:-$HOME/.config}/UnityHub/secondaryInstallPath.json")" 2>/dev/null | tr -d '\r')"
  for p in "$other/$v/Editor/Unity.exe" "$other/$v/Unity.app/Contents/MacOS/Unity" "$other/$v/Editor/Unity" "/c/Program Files/Unity/Hub/Editor/$v/Editor/Unity.exe" "/Applications/Unity/Hub/Editor/$v/Unity.app/Contents/MacOS/Unity" "$HOME/Unity/Hub/Editor/$v/Editor/Unity"; do
    [ -e "$p" ] && { echo "$p"; return; }
  done
  echo "Unity $v not found, set UNITY" >&2; return 1
}

run() { # log file, then Unity's arguments
  local log="$1"; shift
  timeout "${LIMIT:-900}" "$unity" -batchmode -projectPath "$(native "$project")" -logFile "$(native "$log")" "$@"
  local code=$?
  [ $code = 124 ] && echo "stopped after ${LIMIT:-900} s"
  grep -h "error CS" "$log" | sort -u | head -20
  return $code
}

if [ "$cmd" = copy ]; then
  copy="${1:?folder of the copy}"
  [ -e "$copy" ] && { echo "$copy exists already" >&2; exit 1; }
  git clone -q "$project" "$copy" || exit 1
  git -C "$copy" remote set-url origin "$(git -C "$project" remote get-url origin)"
  # Library saves the first import. Its lock files belong to the open Editor and may refuse to be copied.
  cp -r "$project/Library" "$copy/Library" 2>/dev/null
  # Pictures that were never pushed exist only in the project: a later merge or checkout needs them here
  lfs="$(git -C "$project" rev-parse --path-format=absolute --git-common-dir)/lfs/objects"; [ -d "$lfs" ] && mkdir -p "$copy/.git/lfs" && cp -rn "$lfs" "$copy/.git/lfs/" 2>/dev/null
  echo "copied $(git -C "$copy" log -1 --format='%h %s'). Changes that were not committed are not in it."
  exit 0
fi

unity="$(find_unity)" || exit 1
# On Windows an open Editor holds this file. Elsewhere Unity itself refuses to start.
lock="$project/Temp/UnityLockfile"
if [ -e "$lock" ] && ! { : >> "$lock"; } 2>/dev/null; then echo "an Editor has this project open: work on a copy" >&2; exit 1; fi
mkdir -p "$project/Logs"; failed=0

case "$cmd" in
  test)
    for mode in "$@"; do
      xml="$project/Logs/$mode.xml"; : > "$xml"   # so that an old result is never read
      run "$project/Logs/$mode.log" -runTests -testPlatform "$mode" -testResults "$(native "$xml")" ${FILTER:+-testFilter "$FILTER"} || failed=1
      "$py" - "$(native "$xml")" "$mode" <<'PY' || failed=1
import sys, xml.etree.ElementTree as E
try: run = E.parse(sys.argv[1]).getroot()
except (OSError, E.ParseError): sys.exit(f'{sys.argv[2]}: no results, read the log')
print(f"{sys.argv[2]}: {run.get('passed')} passed, {run.get('failed')} failed, {run.get('skipped')} skipped")
for t in run.iter('test-case'):
    if t.get('result') == 'Failed': print('FAILED', t.get('fullname'), '\n   ', (t.findtext('failure/message') or '').strip()[:500])
sys.exit(run.get('failed') != '0' or run.get('total') == '0')
PY
    done;;
  method)
    case "$unity" in *\(*) echo "Unity's path has brackets, so Android builds fail: set UNITY to Unity.exe through a folder link" >&2;; esac
    run "$project/Logs/method.log" -quit -executeMethod "${1:?Class.Method}" || failed=1
    grep -A8 -m1 -E "^[A-Za-z.]*Exception" "$project/Logs/method.log";;
  *) echo "copy, test or method" >&2; exit 1;;
esac
exit $failed
