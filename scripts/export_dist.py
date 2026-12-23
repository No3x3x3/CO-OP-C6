#!/usr/bin/env python3
"""Export build_c6/<profile> artifacts to dist/<profile>/ and check ota_0 margin."""
import sys, json, shutil, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from co_op_c6 import *

def main(profile):
    meta = PROFILES[profile]
    b = ROOT / "build_c6" / profile
    cfg = parse_defaults(b / "sdkconfig")
    for l in (b / "sdkconfig").read_text().splitlines():
        if l.startswith("# CONFIG_") and l.endswith(" is not set"):
            cfg.setdefault(l.split()[1], "n")
    parts = {p["name"]: p for p in parse_partitions(ROOT / meta["csv"])}
    app = b / "co_op_c6.bin"
    size = app.stat().st_size
    slot = parts["ota_0"]["size"]
    free = slot - size
    pct = 100.0 * free / slot
    print(f"{profile}: app {size} B, ota_0 {slot} B, free {free/1024:.1f} KB ({pct:.1f}%)")
    if pct < MIN_FREE_PCT:
        print(f"ERROR: free space {pct:.1f}% < required {MIN_FREE_PCT}%"); return 1
    v = read_hosted_version()
    out = ROOT / "dist" / profile
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copy(b / "bootloader/bootloader.bin", out / "bootloader.bin")
    shutil.copy(b / "partition_table/partition-table.bin", out / "partition-table.bin")
    shutil.copy(b / "ota_data_initial.bin", out / "ota_data_initial.bin")
    shutil.copy(app, out / "co_op_c6.bin")
    ota = out / ota_name(profile, v)
    shutil.copy(app, ota)
    flash = (f"esptool.py --chip esp32c6 -b 460800 --before default_reset --after hard_reset write_flash "
             f"--flash_mode dio --flash_freq 80m --flash_size {meta['flash_mb']}MB "
             f"0x0 bootloader.bin 0x8000 partition-table.bin "
             f"{parts['otadata']['offset']:#x} ota_data_initial.bin "
             f"{parts['ota_0']['offset']:#x} co_op_c6.bin\n")
    (out / "flash_command.txt").write_text(flash)
    yes = lambda k: cfg.get(k) == "y"
    manifest = {
        "profile": profile,
        "esp_hosted": v,
        "target": "esp32c6",
        "transport": "sdio_4bit",
        "flash_size_mb": meta["flash_mb"],
        "flash_size_bytes": meta["flash_mb"] * 1024 * 1024,
        "partition_table": meta["csv"],
        "ota_0_size": slot,
        "flags": {
            "wifi": yes("CONFIG_ESP_HOSTED_CP_FEAT_WIFI"),
            "softap": yes("CONFIG_ESP_WIFI_SOFTAP_SUPPORT"),
            "ble": yes("CONFIG_ESP_HOSTED_CP_FEAT_BT"),
            "pm": yes("CONFIG_PM_ENABLE"),
            "ieee802154": yes("CONFIG_IEEE802154_ENABLED"),
            "nw_split": yes("CONFIG_ESP_HOSTED_CP_FEAT_NW_SPLIT"),
        },
        "ota_file": ota.name,
        "binary_size": size,
        "sha256": sha256(ota),
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
