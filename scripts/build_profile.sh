#!/usr/bin/env bash
# Usage: scripts/build_profile.sh <profile>|all
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PROFILES=(waveshare_p4_wifi6_devkit m5stack_tab5 jc_esp32p4_m3_dev)
[[ $# -eq 1 ]] || { echo "usage: $0 <profile>|all (${PROFILES[*]})"; exit 2; }
[[ -n "${IDF_PATH:-}" ]] || { echo "IDF_PATH not set: source ESP-IDF export.sh first"; exit 2; }
export IDF_TARGET=esp32c6

build_one() {
  local p="$1"
  [[ -f "boards/$p.defaults" ]] || { echo "unknown profile: $p"; return 2; }
  local dir="build_c6/$p"
  echo "=== building $p ==="
  # sdkconfig wins over *.defaults: regenerate it when a defaults file is newer
  if [[ -f "$dir/sdkconfig" && ( sdkconfig.defaults -nt "$dir/sdkconfig" || "boards/$p.defaults" -nt "$dir/sdkconfig" ) ]]; then
    rm -f "$dir/sdkconfig"
  fi
  idf.py -B "$dir" -D "SDKCONFIG=$dir/sdkconfig" \
         -D "SDKCONFIG_DEFAULTS=sdkconfig.defaults;boards/$p.defaults" build 2>&1 \
    | grep -E "error:|FAILED:|Error|Project build complete|Warning: .*(Kconfig|deprecated|ignored)" | tail -n 60 || true
  [[ -f "$dir/co_op_c6.bin" ]] || { echo "BUILD FAILED: $p"; return 1; }
  python3 scripts/check_resolved.py "$p"
  python3 scripts/export_dist.py "$p"
}

if [[ "$1" == all ]]; then for p in "${PROFILES[@]}"; do build_one "$p"; done
else build_one "$1"; fi
