#!/usr/bin/env bash
set -euo pipefail

archive_url="https://github.com/aleksanderpalamar/my_skills/archive/refs/heads/main.tar.gz"
script="${BASH_SOURCE[0]:-}"
workdir=""

cleanup() {
  [[ -z "$workdir" ]] || rm -rf "$workdir"
}

download_skills() {
  workdir="$(mktemp -d)"
  curl --fail --silent --show-error --location --retry 3 --output "$workdir/skills.tar.gz" "$archive_url"
  tar -xzf "$workdir/skills.tar.gz" -C "$workdir" --strip-components 1
}

install_skill() {
  local origin="$1" target="$2" mode="$3"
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

main() {
  local mode="${1:-}" source_dir root skill
  [[ -z "$mode" || "$mode" == --substituir ]] || { echo "Opção inválida: $mode. Use --substituir ou nenhuma." >&2; exit 2; }
  trap cleanup EXIT

  if [[ -n "$script" && -d "$(dirname "$script")/skills" ]]; then
    source_dir="$(cd "$(dirname "$script")" && pwd)/skills"
  else
    download_skills
    source_dir="$workdir/skills"
  fi
  [[ -d "$source_dir" ]] || { echo "Skills não encontradas no download." >&2; exit 1; }

  for root in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
    mkdir -p "$root"
    for skill in "$source_dir"/*/; do
      install_skill "${skill%/}" "$root/$(basename "$skill")" "$mode"
    done
  done
  echo "Concluído."
}

main "$@"
