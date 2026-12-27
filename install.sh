#!/usr/bin/env bash
# Installs the unity-gamedev-team into a Unity project, or updates it there (macOS/Linux/Git Bash).
# Usage: ./install.sh /path/to/MyGame [--force]
# A file that equals any version in this repo's history was not edited in the project, so it is updated or removed.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
project="$(cd "${1:?usage: ./install.sh /path/to/UnityProject [--force]}" && pwd)"
force="${2:-}"
dst="$project/.claude"

[ -d "$project/Assets" ] || echo "warning: no Assets folder in $project"

# Did the team ever have this content at this path?
ours() {
  local hash; hash="$(git -C "$here" hash-object --path "claude/$1" --stdin < "$dst/$1" 2>/dev/null)" || return 1
  git -C "$here" log --format= --raw --no-abbrev -- "claude/$1" | awk '{print $4}' | grep "$hash" >/dev/null
}

copied=0; kept=0; removed=0
while IFS= read -r -d '' f; do
  rel="${f#"$here"/claude/}"; target="$dst/$rel"
  if [ -f "$target" ]; then
    cmp -s "$f" "$target" && continue
    if [ "$force" != "--force" ] && ! ours "$rel"; then echo "kept (edited):  $rel"; kept=$((kept+1)); continue; fi
  fi
  mkdir -p "$(dirname "$target")"; cp "$f" "$target"; copied=$((copied+1))
done < <(find "$here/claude" -type f -print0)

while IFS= read -r path; do
  rel="${path#claude/}"
  { [ -n "$rel" ] && [ ! -e "$here/$path" ] && [ -f "$dst/$rel" ] && ours "$rel"; } || continue
  rm "${dst:?}/${rel:?}"; rmdir "$(dirname "$dst/$rel")" 2>/dev/null || true
  echo "removed:  $rel"; removed=$((removed+1))
done < <({ git -C "$here" log --format= --name-only --diff-filter=D --no-renames -- claude; git -C "$here" diff HEAD --name-only --diff-filter=D --no-renames -- claude 2>/dev/null; } | sort -u)

md="$project/CLAUDE.md"
if [ -f "$md" ] && grep -q "unity-gamedev-team:start" "$md"; then
  new="$(awk -v block="$here/CLAUDE.md" '
    /unity-gamedev-team:start/ { while ((getline line < block) > 0) { sub(/\r$/, "", line); print line } skip = 1 }
    !skip { print }
    /unity-gamedev-team:end/ { skip = 0 }' "$md")"
  printf '%s\n' "$new" > "$md"
  echo "CLAUDE.md: block updated"
elif [ -f "$md" ]; then
  printf '\n' >> "$md"; cat "$here/CLAUDE.md" >> "$md"; echo "CLAUDE.md: block appended"
else
  cp "$here/CLAUDE.md" "$md"; echo "CLAUDE.md: created"
fi
echo "Done: $copied installed or updated, $removed removed, $kept kept. Open Claude Code in $project and run /new-game or /build-game."
