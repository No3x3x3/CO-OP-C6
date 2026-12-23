import sys, pathlib, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
from co_op_c6 import *

KB64 = 0x10000
class T(unittest.TestCase):
    def check(self, csv, flash):
        parts = parse_partitions(ROOT / csv)
        self.assertEqual([p["name"] for p in parts], ["nvs", "otadata", "phy_init", "ota_0", "ota_1"])
        prev_end = 0x8000 + 0x1000          # partition table occupies 0x8000..0x9000
        for p in parts:
            self.assertGreaterEqual(p["offset"], prev_end, f"{p['name']} overlaps")
            prev_end = p["offset"] + p["size"]
        self.assertLessEqual(prev_end, flash)
        by = {p["name"]: p for p in parts}
        for n in ("ota_0", "ota_1"):
            self.assertEqual(by[n]["offset"] % KB64, 0, n + " offset not 64K aligned")
            self.assertEqual(by[n]["size"] % KB64, 0, n + " size not 64K aligned")
        self.assertEqual(by["ota_0"]["size"], by["ota_1"]["size"])
        self.assertEqual(by["nvs"]["size"], 24 * 1024)
        self.assertEqual(by["otadata"]["size"], 8 * 1024)
        self.assertEqual(by["phy_init"]["size"], 4 * 1024)
        self.assertEqual(prev_end, flash, "flash not fully used")
    def test_4mb(self): self.check("partitions_4mb_ota.csv", 4 * 1024 * 1024)
    def test_8mb(self): self.check("partitions_8mb_ota.csv", 8 * 1024 * 1024)
unittest.main()
