# CO-OP-C6

Multi-profile firmware for the **ESP32-C6 co-processor** (ESP-Hosted, SDIO 2.0 4-bit) used with ESP32-P4 hosts.
Built with **ESP-IDF 6.1.1** on **esp-hosted-mcu `esp_hosted` 3.1.0** (git submodule `components/esp_hosted`, tag `v3.1.0`,
commit `235aca95b52e3501b55eeb610b0275d288edc8c2`). IEEE 802.15.4 and Network Split (lwIP on C6) are disabled in all profiles; Slave OTA over SDIO is always available.

## Profiles

| Profile | P4 project | `esp_hosted` | Flash | Wi-Fi 6 | BLE 5 | PM | `ota_0` slot | Binary | Free in `ota_0` |
|---|---|---|---|---|---|---|---|---|---|
| `waveshare_p4_wifi6_devkit` | G3_0 | 3.1.0 | 8 MB | STA+SoftAP | yes (VHCI/SDIO) | off | 4128768 B | 1429792 B | 2635.7 KB (65.4%) |
| `m5stack_tab5` | MRMR-1 | 3.1.0 | 4 MB | STA (+SoftAP code, required to link esp_hosted CP) | yes (VHCI/SDIO) | on (modem sleep) | 2031616 B | 1363056 B | 652.9 KB (32.9%) |
| `rgbarbar_p4_c6` | RGBarbar | 3.1.0 | 4 MB | STA+SoftAP, IRAM opt | **off** | off | 2031616 B | 1087088 B | 922.4 KB (46.5%) |

SDIO pins are fixed in silicon (CMD=18, CLK=19, D0..D3=20..23). GPIO2 (C6_IO2↔P4 GPIO6) and strapping pins 4/5/8/9/15 are not used.
Partitions: 4 MB → `ota_0`/`ota_1` 0x1F0000 each @0x20000/0x210000; 8 MB → 0x3F0000 each @0x20000/0x410000.

## Host compatibility (ESP32-P4)

In the `idf_component.yml` of **G3_0**, **MRMR-1** and **RGBarbar**:
```yaml
dependencies:
  espressif/esp_hosted: "==3.1.0"
```
Host and co-processor must run the same `esp_hosted` version. `manifest.json` in each package carries the version and `sha256`.

## Clone

```bash
git clone --recurse-submodules <repo-url>   # or: git submodule update --init --recursive
```

## Build, verify

```bash
. $IDF_PATH/export.sh
scripts/build_profile.sh all                 # or one profile; output: build_c6/<profile>/, dist/<profile>/
cmake -S tests -B build_host && cmake --build build_host && (cd build_host && ctest --output-on-failure)
python3 scripts/check_resolved.py <profile>  # every symbol in defaults survived Kconfig resolution (also run by build_profile.sh)
```
`build_profile.sh` fails when `ota_0` has < 10 % free. It regenerates the profile `sdkconfig` when a `.defaults` file is newer.

**Off-board verification:** `qemu-system-riscv32` here supports only `esp32c3` (no ESP32-C6 machine), so it is not used.
Off-board checks are `ctest` in `build_host/` and `check_resolved.py`; runtime behaviour is tested on hardware.

Optional smoke test in Wokwi (not a gate; needs `WOKWI_CLI_TOKEN` in your environment): `scripts/smoke_wokwi.sh <profile>|all`,
logs in `build_c6/wokwi/<profile>/serial.log`.

## Releases

Each GitHub Release (`v3.1.0`) has `co_op_c6_<profile>_v3.1.0.zip` per profile plus `SHA256SUMS.txt`. A zip contains:
`bootloader.bin`, `partition-table.bin`, `ota_data_initial.bin`, `co_op_c6.bin`, `esp_hosted_c6_<profile>_v3.1.0.bin` (Slave OTA image), `flash_command.txt`, `manifest.json`.
Verify: `sha256sum -c SHA256SUMS.txt`.

### First flash over UART
Unzip the package for your board and run inside it (`flash_command.txt` has the exact line; use `8MB` for `waveshare_p4_wifi6_devkit`):
```bash
esptool.py --chip esp32c6 -b 460800 --before default_reset --after hard_reset write_flash \
  --flash_mode dio --flash_freq 80m --flash_size 4MB \
  0x0 bootloader.bin 0x8000 partition-table.bin 0xf000 ota_data_initial.bin 0x20000 co_op_c6.bin
```
(`dio` is only the ROM-load mode; the bootloader switches to QIO 80 MHz at runtime.)

### Update via Slave OTA over SDIO
1. Download `esp_hosted_c6_<profile>_v<M.m.p>.bin` (from the zip) and check its `sha256` against `manifest.json`.
2. From the P4 host, push it through the esp_hosted OTA API (see `components/esp_hosted/examples/ota/coprocessor_ota/mcu_host`).
3. Reboot the C6 and confirm the reported version (`EH-3.1.0`).
