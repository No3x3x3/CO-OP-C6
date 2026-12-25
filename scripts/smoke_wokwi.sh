#!/usr/bin/env bash
# Usage: scripts/smoke_wokwi.sh <profile>|all   (needs WOKWI_CLI_TOKEN). Logs in build_c6/wokwi/<profile>/serial.log
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$ROOT"
PROFILES=(waveshare_p4_wifi6_devkit m5stack_tab5 jc_esp32p4_m3_dev)
[[ "$1" == all ]] && list=("${PROFILES[@]}") || list=("$1")
rc=0
for p in "${list[@]}"; do
  d="build_c6/wokwi/$p"; mkdir -p "$d"; cp scripts/wokwi/diagram.json "$d/"
  cat > "$d/wokwi.toml" <<T
[wokwi]
version = 1
firmware = '../../$p/flasher_args.json'
elf = '../../$p/co_op_c6.elf'
T
  wokwi-cli --timeout 10000 --timeout-exit-code 0 --serial-log-file "$d/serial.log" "$d" >"$d/cli.log" 2>&1
  echo "== $p (cli exit $?)"
  if grep -qiE "Guru Meditation|panic|stack overflow|abort\(\)|nvs.*(fail|error)" "$d/serial.log"; then echo "FAIL: $p"; rc=1; fi
  grep -E "cpu_start|Partition Table|boot:|app_main|CO-OP-C6|esp_hosted|eh_" "$d/serial.log" | head -n 12
  tail -n 3 "$d/cli.log"
done
exit $rc
