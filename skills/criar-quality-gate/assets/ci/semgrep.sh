#!/usr/bin/env bash
set -euo pipefail

: "${RUNNER_TEMP:?Defina RUNNER_TEMP para uma pasta temporária}"
output="${1:?Informe a pasta do relatório}"
shift
[[ $# -gt 0 ]] || { echo "Informe ao menos um grupo de regras." >&2; exit 1; }

commit=bcee624f7732fd29d7fea9a3256a4aa9d3a9bbe3
tool="$RUNNER_TEMP/semgrep-1.189.0"
rules="$RUNNER_TEMP/semgrep-rules-$commit"
python3 -m venv "$tool"
"$tool/bin/pip" install --quiet --disable-pip-version-check --require-hashes --only-binary :all: \
  --requirement ci/semgrep.lock
git init --quiet "$rules"
git -C "$rules" fetch --quiet --depth 1 https://github.com/semgrep/semgrep-rules.git "$commit"
git -C "$rules" checkout --quiet --force "$commit"

configs=()
for group in "$@"; do
  mapfile -t folders < <(find "$rules/$group" -type d -name security)
  [[ ${#folders[@]} -gt 0 ]] || { echo "Grupo sem regras de segurança: $group" >&2; exit 1; }
  for folder in "${folders[@]}"; do
    configs+=(--config "$folder")
  done
done

mkdir -p "$output"
"$tool/bin/semgrep" scan --quiet --metrics=off --disable-version-check --jobs 2 \
  "${configs[@]}" --sarif --output "$output/semgrep.sarif" .
