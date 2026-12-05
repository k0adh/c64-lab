#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
out=$(mktemp -d)
petcat -w2 -o "$out/hello.prg" -- hello.bas

status=0
GSETTINGS_BACKEND=memory timeout 30s xvfb-run -a x64sc \
  +sound -autostartprgmode 1 -autostart "$out/hello.prg" \
  -limitcycles 10000000 -exitscreenshot "$out/hello.png" \
  >"$out/vice.log" 2>&1 || status=$?

# VICE can return 1 when it reaches the requested cycle limit.
if [[ $status -gt 1 || ! -s "$out/hello.png" ]] ||
   ! grep -Fq 'cycle limit reached' "$out/vice.log"; then
  cat "$out/vice.log" >&2
  exit 1
fi
printf 'Screenshot: %s\n' "$out/hello.png"
