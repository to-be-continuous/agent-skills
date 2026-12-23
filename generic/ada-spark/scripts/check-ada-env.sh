#!/usr/bin/env bash
set -euo pipefail

echo "=== Ada/SPARK Environment Check ==="
if [[ -f /etc/os-release ]]; then
  grep -E '^(NAME|ID|PRETTY_NAME)=' /etc/os-release
fi
if command -v ldd >/dev/null 2>&1; then
  ldd --version | head -n 1
fi
echo "--- Tools on PATH ---"
for cmd in alr gnat gnatmake gprbuild gprconfig gnatprove gnatformat gnatcov gnattest ada_language_server z3 cvc5 alt-ergo why3 gdb gcc; do
  if path="$(command -v "$cmd" 2>/dev/null)"; then
    printf "OK      %-20s %s\n" "$cmd" "$path"
  else
    printf "MISSING %-20s\n" "$cmd"
  fi
done

echo "--- Alire standalone prefix (~/.alire/bin) ---"
if [[ -d "$HOME/.alire/bin" ]]; then
  ls -1 "$HOME/.alire/bin"
else
  echo "(not present)"
fi

if command -v alr >/dev/null 2>&1; then
  echo "--- alr version ---"
  alr version || true
  echo "--- alr toolchain ---"
  alr toolchain || true
fi
