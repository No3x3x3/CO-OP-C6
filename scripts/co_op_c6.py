"""Shared helpers: partition CSV parsing, profile constants, manifest/name builders."""
import re, json, hashlib, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILES = {
    "waveshare_p4_wifi6_devkit": {"flash_mb": 8, "csv": "partitions_8mb_ota.csv"},
    "m5stack_tab5":              {"flash_mb": 4, "csv": "partitions_4mb_ota.csv"},
    "jc_esp32p4_m3_dev":            {"flash_mb": 4, "csv": "partitions_4mb_ota.csv"},
}
OTA_NAME_RE = re.compile(r"^esp_hosted_c6_([a-z0-9_]+)_v(\d+)\.(\d+)\.(\d+)\.bin$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
MIN_FREE_PCT = 10.0   # required safety margin in ota_0

def parse_partitions(path):
    parts = []
    for line in pathlib.Path(path).read_text().splitlines():
        line = line.split("#")[0].strip()
        if not line:
            continue
        f = [x.strip() for x in line.split(",")]
        parts.append({"name": f[0], "type": f[1], "subtype": f[2],
                      "offset": int(f[3], 0), "size": int(f[4], 0)})
    return parts

def read_hosted_version(path=ROOT / "HOSTED_VERSION.txt"):
    d = dict(l.split("=", 1) for l in pathlib.Path(path).read_text().splitlines() if "=" in l)
    return {"major": int(d["major"]), "minor": int(d["minor"]), "patch": int(d["patch"]),
            "source": d.get("git_rev") or "local-archive"}

def ota_name(profile, v):
    return f"esp_hosted_c6_{profile}_v{v['major']}.{v['minor']}.{v['patch']}.bin"

def parse_defaults(path):
    d = {}
    for l in pathlib.Path(path).read_text().splitlines():
        m = re.match(r'\s*(CONFIG_\w+)=(.*)', l)
        if m:
            d[m[1]] = m[2].strip().strip('"')
    return d

def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
