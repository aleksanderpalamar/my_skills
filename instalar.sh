#!/usr/bin/env bash
set -euo pipefail

source_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/skills"
mode="${1:-}"
[[ -z "$mode" || "$mode" == --substituir ]] || { echo "Uso: $0 [--substituir]" >&2; exit 2; }

install_skill() {
  local origin="$1" target="$2"
  if [[ ! -e "$target" ]]; then
    cp -r "$origin" "$target"
    echo "instalada: $target"
    return
  fi
  diff -rq "$origin" "$target" >/dev/null && return
  if [[ "$mode" != --substituir ]]; then
    echo "diferente, mantida: $target"
    return
  fi
  rm -rf "$target"
  cp -r "$origin" "$target"
  echo "substituída: $target"
}

for root in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  mkdir -p "$root"
  for skill in "$source_dir"/*/; do
    install_skill "${skill%/}" "$root/$(basename "$skill")"
  done
done
echo "Concluído."
