import sys, json, pathlib, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
from co_op_c6 import *

REQ = {"profile", "esp_hosted", "target", "transport", "flash_size_mb", "flash_size_bytes",
       "flags", "ota_file", "binary_size", "sha256", "ota_0_size"}

def validate(m, profile):
    assert REQ <= m.keys(), REQ - m.keys()
    assert m["profile"] == profile
    assert {"major", "minor", "patch", "source"} <= m["esp_hosted"].keys()
    assert {"wifi", "ble", "pm"} <= m["flags"].keys()
    assert SHA_RE.match(m["sha256"])
    assert m["flash_size_mb"] == PROFILES[profile]["flash_mb"]
    assert m["binary_size"] > 0 and m["binary_size"] <= m["ota_0_size"]
    mt = OTA_NAME_RE.match(m["ota_file"])
    assert mt and mt[1] == profile
    assert [int(x) for x in mt.groups()[1:]] == [m["esp_hosted"][k] for k in ("major", "minor", "patch")]

class T(unittest.TestCase):
    def test_name_builder(self):
        v = read_hosted_version()
        for p in PROFILES:
            self.assertTrue(OTA_NAME_RE.match(ota_name(p, v)))
        self.assertEqual(ota_name("m5stack_tab5", {"major": 3, "minor": 1, "patch": 0}),
                         "esp_hosted_c6_m5stack_tab5_v3.1.0.bin")
    def test_hosted_version_file(self):
        v = read_hosted_version()
        self.assertEqual((v["major"], v["minor"], v["patch"]), (3, 1, 0))
        self.assertRegex(v["source"], r"^([0-9a-f]{40}|local-archive)$")
    def test_schema_rejects_bad(self):
        good = {"profile": "m5stack_tab5", "esp_hosted": {"major": 3, "minor": 1, "patch": 0, "source": "x"},
                "target": "esp32c6", "transport": "sdio_4bit", "flash_size_mb": 4, "flash_size_bytes": 4 << 20,
                "flags": {"wifi": True, "ble": True, "pm": True}, "ota_file": "esp_hosted_c6_m5stack_tab5_v3.1.0.bin",
                "binary_size": 100, "sha256": "a" * 64, "ota_0_size": 1000}
        validate(good, "m5stack_tab5")
        for k, v in (("sha256", "xyz"), ("ota_file", "foo.bin"), ("binary_size", 5000)):
            bad = dict(good, **{k: v})
            with self.assertRaises(AssertionError): validate(bad, "m5stack_tab5")
    def test_dist_manifests(self):
        for p in PROFILES:
            f = ROOT / "dist" / p / "manifest.json"
            if not f.exists(): continue
            m = json.loads(f.read_text()); validate(m, p)
            self.assertEqual(sha256(f.parent / m["ota_file"]), m["sha256"])
            self.assertEqual((f.parent / m["ota_file"]).stat().st_size, m["binary_size"])
unittest.main()
