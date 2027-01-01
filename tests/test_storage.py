from __future__ import annotations

import importlib.util
from pathlib import Path
import tempfile
import unittest


STORAGE_PATH = (
    Path(__file__).parents[1]
    / "custom_components"
    / "zaehlerstand"
    / "storage.py"
)
SPEC = importlib.util.spec_from_file_location("zaehlerstand_storage", STORAGE_PATH)
STORAGE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STORAGE)


class ZaehlerstandStoreTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_directory.name) / "zaehlerstand.sqlite3"
        self.store = STORAGE.ZaehlerstandStore(self.database_path)

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    @staticmethod
    def data(date: str = "2025-01-01", **overrides):
        values = {
            "date": date,
            "meter_0788": 1000,
            "meter_0374": 2000,
            "gas": 300,
        }
        values.update(overrides)
        return values

    def test_create_list_and_persistence(self) -> None:
        self.assertIsNone(self.store.get_latest_reading())
        first = self.store.create_reading(self.data())
        second = self.store.create_reading(
            self.data("2025-02-01", meter_0788=1100, note="  Monatsendstand  ")
        )

        self.assertIsNone(first["note"])
        self.assertEqual(second["note"], "Monatsendstand")
        self.assertEqual(
            [reading["id"] for reading in self.store.list_readings()],
            [second["id"], first["id"]],
        )
        self.assertEqual(self.store.get_latest_reading()["id"], second["id"])

        reopened = STORAGE.ZaehlerstandStore(self.database_path)
        self.assertEqual(len(reopened.list_readings()), 2)
        self.assertEqual(reopened.get_latest_reading()["meter_0788"], 1100)

    def test_required_fields_and_validation(self) -> None:
        for field in ("date", "meter_0788", "meter_0374", "gas"):
            values = self.data()
            del values[field]
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.store.create_reading(values)

        for value in ("01.01.2025", "2025-1-01", "not-a-date"):
            with self.subTest(date=value), self.assertRaises(ValueError):
                self.store.create_reading(self.data(date=value))

        for value in (-1, True, float("nan"), float("inf"), "not-a-number"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.store.create_reading(self.data(meter_0788=value))

        with self.assertRaises(ValueError):
            self.store.create_reading(self.data(note=123))

    def test_update_and_latest_reading(self) -> None:
        first = self.store.create_reading(self.data("2025-01-01"))
        second = self.store.create_reading(self.data("2025-02-01"))

        updated = self.store.update_reading(
            first["id"], {"date": "2025-03-01", "meter_0788": 1200}
        )
        self.assertEqual(updated["date"], "2025-03-01")
        self.assertEqual(updated["meter_0374"], 2000)
        self.assertEqual(self.store.get_latest_reading()["id"], first["id"])
        self.assertEqual(self.store.get_latest_reading()["meter_0788"], 1200)

        self.store.update_reading(second["id"], {"note": "Korrektur"})
        self.assertEqual(self.store.get_latest_reading()["id"], first["id"])

        corrected = self.store.update_reading(first["id"], {"meter_0788": 1150})
        self.assertEqual(corrected["meter_0788"], 1150)
        self.assertEqual(self.store.get_latest_reading()["meter_0788"], 1150)

        with self.assertRaises(LookupError):
            self.store.update_reading(9999, {"note": "fehlt"})

    def test_delete_requires_confirmation_and_updates_latest(self) -> None:
        first = self.store.create_reading(self.data("2025-01-01"))
        second = self.store.create_reading(self.data("2025-02-01"))

        with self.assertRaises(ValueError):
            self.store.delete_reading(second["id"])
        result = self.store.delete_reading(second["id"], confirm=True)
        self.assertEqual(result["action"], "deleted")
        self.assertEqual(self.store.get_latest_reading()["id"], first["id"])

        with self.assertRaises(LookupError):
            self.store.delete_reading(second["id"], confirm=True)

    def test_partial_update_and_optional_note(self) -> None:
        reading = self.store.create_reading(self.data(note="Notiz"))
        updated = self.store.update_reading(reading["id"], {"note": None})
        self.assertIsNone(updated["note"])
        self.assertEqual(updated["date"], reading["date"])
        self.assertEqual(updated["gas"], reading["gas"])

        unchanged = self.store.update_reading(reading["id"], {})
        self.assertEqual(unchanged["id"], reading["id"])


if __name__ == "__main__":
    unittest.main()
