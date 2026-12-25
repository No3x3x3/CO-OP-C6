# CO-OP-C6

Multi-profile firmware for the **ESP32-C6** co-processor (**ESP-Hosted**, SDIO 2.0 4-bit) used with **ESP32-P4** hosts.

Built with **ESP-IDF 6.1.1** and **esp-hosted-mcu** (`esp_hosted` `3.1.0`, submodule `components/esp_hosted`, tag `v3.1.0`, commit `235aca95b52e3501b55eeb610b0275d288edc8c2`).  
IEEE 802.15.4 and Network Split (lwIP on C6) are disabled in all profiles; Slave OTA over SDIO is enabled.

## Profiles

| Profile | `esp_hosted` | Flash | Wi-Fi 6 | BLE 5 | PM | `ota_0` slot | Binary | Free in `ota_0` |
|---|---:|---:|---|---|---|---|---:|---:|
| `waveshare_p4_wifi6_devkit` | `3.1.0` | 8 MB | STA+SoftAP | yes (VHCI/SDIO) | off | 4128768 B | 1429792 B | 2635.7 KB (65.4%) |
| `m5stack_tab5` | `3.1.0` | 4 MB | STA (+SoftAP code*) | yes (VHCI/SDIO) | on (modem sleep) | 2031616 B | 1363056 B | 652.9 KB (32.9%) |
| `jc_esp32p4_m3_dev` | `3.1.0` | 4 MB | STA+SoftAP, IRAM opt | off | off | 2031616 B | 1087088 B | 922.4 KB (46.5%) |

*\*SoftAP code stays linked as required by `esp_hosted` CP.*

- **SDIO pins (fixed on ESP32-C6):** `CMD=18`, `CLK=19`, `D0..D3=20..23`.
- **Reserved / unused pins:** `GPIO2` and strapping pins `4/5/8/9/15`.
- **Partitions:**
  - `4 MB`: `ota_0` `0x1F0000` @ `0x20000`, `ota_1` `0x1F0000` @ `0x210000`
  - `8 MB`: `ota_0` `0x3F0000` @ `0x20000`, `ota_1` `0x3F0000` @ `0x410000`

## Host compatibility (ESP32-P4)

Add to your host project's `idf_component.yml`:

```yaml
dependencies:
  espressif/esp_hosted: "==3.1.0"
```

Host and co-processor must run the same `esp_hosted` version. Each release package contains a `manifest.json` with the version and `sha256`.

## Clone

```bash
git clone --recurse-submodules https://github.com/No3x3x3/CO-OP-C6.git
# or, in an existing clone: git submodule update --init --recursive
```

## Build and verify

```bash
. $IDF_PATH/export.sh
scripts/build_profile.sh all        # or a single profile; output: build_c6/<profile>/, dist/<profile>/
cmake -S tests -B build_host && cmake --build build_host && (cd build_host && ctest --output-on-failure)
python3 scripts/check_resolved.py <profile>
```

`build_profile.sh` fails when `ota_0` has less than 10% free space.

## Releases

Each GitHub Release has `co_op_c6_<profile>_v3.1.0.zip` per profile plus `SHA256SUMS.txt` (`sha256sum -c SHA256SUMS.txt`). A package contains
`bootloader.bin`, `partition-table.bin`, `ota_data_initial.bin`, `co_op_c6.bin`, `esp_hosted_c6_<profile>_v3.1.0.bin` (Slave OTA image), `flash_command.txt` and `manifest.json`.

### First flash over UART

Run inside the unzipped package (`flash_command.txt` has the exact line; use `8MB` for `waveshare_p4_wifi6_devkit`):

```bash
esptool.py --chip esp32c6 -b 460800 --before default_reset --after hard_reset write_flash \
  --flash_mode dio --flash_freq 80m --flash_size 4MB \
  0x0 bootloader.bin 0x8000 partition-table.bin 0xf000 ota_data_initial.bin 0x20000 co_op_c6.bin
```

### Update via Slave OTA over SDIO

1. Take `esp_hosted_c6_<profile>_v<M.m.p>.bin` from the package and verify its `sha256` against `manifest.json`.
2. Push it from the ESP32-P4 host with the esp_hosted OTA API (see `components/esp_hosted/examples/ota/coprocessor_ota/mcu_host`).
3. Reboot the C6 and check that it reports `EH-3.1.0`.
