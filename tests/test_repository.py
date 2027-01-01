from __future__ import annotations

import json
from pathlib import Path
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).parents[1]
INTEGRATION = ROOT / "custom_components" / "zaehlerstand"


class RepositoryStructureTest(unittest.TestCase):
    def test_hacs_and_manifest_metadata(self) -> None:
        hacs = json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))
        manifest = json.loads((INTEGRATION / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(hacs["name"], "Zählerstand")
        self.assertEqual(manifest["domain"], "zaehlerstand")
        self.assertEqual(manifest["version"], "1.0.0")
        self.assertTrue(manifest["codeowners"])
        self.assertTrue(
            {"frontend", "http", "sensor", "websocket_api"}.issubset(
                manifest["dependencies"]
            )
        )

    def test_frontend_and_sensor_registration(self) -> None:
        for filename in ("zaehlerstand-common.js", "zaehlerstand-card.js"):
            self.assertTrue((INTEGRATION / "www" / filename).is_file())
        self.assertFalse((ROOT / "www").exists())
        init = (INTEGRATION / "__init__.py").read_text(encoding="utf-8")
        self.assertIn("async_register_static_paths", init)
        self.assertIn("add_extra_js_url", init)
        self.assertIn("async_forward_entry_setups", init)
        sensor = (INTEGRATION / "sensor.py").read_text(encoding="utf-8")
        for value in (
            "SensorDeviceClass.ENERGY",
            "SensorDeviceClass.GAS",
            "UnitOfEnergy.KILO_WATT_HOUR",
            "UnitOfVolume.CUBIC_METERS",
            "SensorStateClass.TOTAL",
        ):
            self.assertIn(value, sensor)

    def test_card_fields_and_crud_commands(self) -> None:
        card = (INTEGRATION / "www" / "zaehlerstand-card.js").read_text(encoding="utf-8")
        for field in ("date", "meter_0788", "meter_0374", "gas", "note"):
            self.assertIn(f'name="{field}"', card)
        for command in (
            "zaehlerstand/readings_list",
            "zaehlerstand/reading_create",
            "zaehlerstand/reading_update",
            "zaehlerstand/reading_delete",
        ):
            self.assertIn(command, card + (INTEGRATION / "websocket_api.py").read_text(encoding="utf-8"))
        self.assertIn("window.confirm", card)

    def test_zip_contains_installable_integration(self) -> None:
        with ZipFile(ROOT / "dist" / "zaehlerstand.zip") as archive:
            self.assertIsNone(archive.testzip())
            names = archive.namelist()
            self.assertIn("custom_components/zaehlerstand/manifest.json", names)
            self.assertIn("custom_components/zaehlerstand/www/zaehlerstand-card.js", names)
            self.assertIn("custom_components/zaehlerstand/storage.py", names)
            self.assertFalse(any(name.startswith("www/") for name in names))
            self.assertFalse(any(name.endswith("strings.json") for name in names))


if __name__ == "__main__":
    unittest.main()
