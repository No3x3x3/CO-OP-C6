import sys, pathlib, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
from co_op_c6 import *

def merged(p):
    d = parse_defaults(ROOT / "sdkconfig.defaults")
    d.update(parse_defaults(ROOT / "boards" / f"{p}.defaults"))
    return d
def on(d, k): return d.get(k) == "y"

class T(unittest.TestCase):
    def test_common(self):
        for p in PROFILES:
            d = merged(p)
            self.assertEqual(d["CONFIG_IDF_TARGET"], "esp32c6")
            self.assertTrue(on(d, "CONFIG_XTAL_FREQ_40"))
            self.assertTrue(on(d, "CONFIG_EH_TRANSPORT_CP_SDIO"))
            for bad in ("SPI", "SPI_HD", "UART", "USB_OTG_DEVICE"):
                self.assertFalse(on(d, f"CONFIG_EH_TRANSPORT_CP_{bad}"), bad)
            self.assertFalse(on(d, "CONFIG_IEEE802154_ENABLED"))
            self.assertFalse(on(d, "CONFIG_ESP_HOSTED_CP_FEAT_OPENTHREAD"))
            self.assertFalse(on(d, "CONFIG_ESP_HOSTED_CP_FEAT_NW_SPLIT"))
            self.assertTrue(on(d, "CONFIG_ESP_HOSTED_CP_FEAT_WIFI"))
            self.assertTrue(on(d, "CONFIG_ESP_HOSTED_CP"))
            self.assertEqual(d["CONFIG_ESPTOOLPY_FLASHSIZE_%dMB" % PROFILES[p]["flash_mb"]], "y")
            self.assertEqual(d["CONFIG_PARTITION_TABLE_CUSTOM_FILENAME"], PROFILES[p]["csv"])
            # coherence: PM vs tickless
            if on(d, "CONFIG_FREERTOS_USE_TICKLESS_IDLE"):
                self.assertTrue(on(d, "CONFIG_PM_ENABLE"))
            # BT coherence
            if on(d, "CONFIG_ESP_HOSTED_CP_FEAT_BT"):
                self.assertTrue(on(d, "CONFIG_BT_ENABLED"))
                self.assertTrue(on(d, "CONFIG_BT_CONTROLLER_ONLY"))
                self.assertTrue(on(d, "CONFIG_BT_LE_HCI_INTERFACE_USE_RAM"))
                self.assertTrue(on(d, "CONFIG_ESP_HOSTED_CP_BT_ENABLED"))
            else:
                self.assertFalse(on(d, "CONFIG_BT_ENABLED"))
    def test_waveshare(self):
        d = merged("waveshare_p4_wifi6_devkit")
        self.assertTrue(on(d, "CONFIG_ESP_WIFI_SOFTAP_SUPPORT"))
        self.assertTrue(on(d, "CONFIG_ESP_HOSTED_CP_FEAT_BT"))
        self.assertFalse(on(d, "CONFIG_PM_ENABLE"))
        self.assertFalse(on(d, "CONFIG_FREERTOS_USE_TICKLESS_IDLE"))
        self.assertFalse(on(d, "CONFIG_ESP_HOSTED_CP_FEAT_HOST_PS"))
    def test_tab5(self):
        d = merged("m5stack_tab5")
        self.assertTrue(on(d, "CONFIG_COMPILER_OPTIMIZATION_SIZE"))
        self.assertTrue(on(d, "CONFIG_PM_ENABLE"))
        self.assertTrue(on(d, "CONFIG_ESP_HOSTED_CP_FEAT_BT"))
        self.assertTrue(on(d, "CONFIG_ESP_WIFI_SOFTAP_SUPPORT"))  # required by esp_hosted CP link
    def test_jc_esp32p4_m3_dev(self):
        d = merged("jc_esp32p4_m3_dev")
        self.assertTrue(on(d, "CONFIG_COMPILER_OPTIMIZATION_SIZE"))
        self.assertTrue(on(d, "CONFIG_ESP_WIFI_SOFTAP_SUPPORT"))
        self.assertTrue(on(d, "CONFIG_ESP_WIFI_IRAM_OPT"))
        self.assertTrue(on(d, "CONFIG_ESP_WIFI_RX_IRAM_OPT"))
        self.assertFalse(on(d, "CONFIG_BT_ENABLED"))
        self.assertFalse(on(d, "CONFIG_ESP_HOSTED_CP_FEAT_BT"))
        self.assertFalse(on(d, "CONFIG_PM_ENABLE"))
        self.assertFalse(on(d, "CONFIG_FREERTOS_USE_TICKLESS_IDLE"))
    def test_no_conflicting_duplicates(self):
        for p in PROFILES:
            base = parse_defaults(ROOT / "sdkconfig.defaults")
            over = parse_defaults(ROOT / "boards" / f"{p}.defaults")
            for k in over:
                self.assertNotIn(k, base, f"{k} redefined in {p}")
unittest.main()
