#!/usr/bin/env bash
set -euo pipefail

: "${RUNNER_TEMP:?Defina RUNNER_TEMP para uma pasta temporária}"
mkdir -p "$RUNNER_TEMP"
binary="$RUNNER_TEMP/osv-scanner-2.7.1"
curl --fail --location --retry 3 \
  --output "$binary" \
  https://github.com/google/osv-scanner/releases/download/v2.7.1/osv-scanner_linux_amd64
printf '%s  %s\n' \
  fb7dab19a8bd9bbe5c3189f09d4b7ee1820c9553a23bac202648a56efd2f6ee8 \
  "$binary" | sha256sum --check --strict
chmod +x "$binary"
"$binary" scan source --recursive --allow-no-lockfiles .
