from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, datetime, timezone
import math
from pathlib import Path
import sqlite3
from typing import Any

METER_FIELDS = ("meter_0788", "meter_0374", "gas")


class ZaehlerstandStore:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.database_path, timeout=5)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA busy_timeout = 5000")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                PRAGMA journal_mode = WAL;
                CREATE TABLE IF NOT EXISTS readings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    meter_0788 REAL NOT NULL,
                    meter_0374 REAL NOT NULL,
                    gas REAL NOT NULL,
                    note TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_zaehlerstand_readings_date
                    ON readings(date);
                PRAGMA user_version = 1;
                """
            )

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _date(value: Any) -> str:
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ValueError("date is required")
        if not isinstance(value, str):
            raise ValueError("date must be a string")
        value = value.strip()
        try:
            parsed = date.fromisoformat(value)
        except ValueError as err:
            raise ValueError("date must use YYYY-MM-DD") from err
        if parsed.isoformat() != value:
            raise ValueError("date must use YYYY-MM-DD")
        return value

    @staticmethod
    def _number(value: Any, field: str) -> float:
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ValueError(f"{field} is required")
        if isinstance(value, bool):
            raise ValueError(f"{field} must be a number")
        try:
            number = float(value)
        except (TypeError, ValueError, OverflowError) as err:
            raise ValueError(f"{field} must be a number") from err
        if not math.isfinite(number):
            raise ValueError(f"{field} must be finite")
        if number < 0:
            raise ValueError(f"{field} must not be negative")
        return number

    @staticmethod
    def _note(value: Any) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("note must be a string")
        value = value.strip()
        return value or None

    @staticmethod
    def _identifier(value: Any) -> int:
        if isinstance(value, bool):
            raise ValueError("reading_id must be an integer")
        try:
            identifier = int(value)
        except (TypeError, ValueError, OverflowError) as err:
            raise ValueError("reading_id must be an integer") from err
        if identifier <= 0 or (isinstance(value, float) and not value.is_integer()):
            raise ValueError("reading_id must be positive")
        return identifier

    def _values(self, data: dict[str, Any], creating: bool) -> dict[str, Any]:
        values: dict[str, Any] = {}
        if creating or "date" in data:
            values["date"] = self._date(data.get("date"))
        for field in METER_FIELDS:
            if creating or field in data:
                values[field] = self._number(data.get(field), field)
        if creating or "note" in data:
            values["note"] = self._note(data.get("note"))
        return values

    @staticmethod
    def _reading_dict(row: sqlite3.Row) -> dict[str, Any]:
        return {
            key: row[key]
            for key in (
                "id",
                "date",
                "meter_0788",
                "meter_0374",
                "gas",
                "note",
                "created_at",
                "updated_at",
            )
        }

    def get_reading(self, reading_id: Any) -> dict[str, Any]:
        reading_id = self._identifier(reading_id)
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM readings WHERE id = ?", (reading_id,)
            ).fetchone()
            if row is None:
                raise LookupError("reading_not_found")
            return self._reading_dict(row)

    def list_readings(self) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT * FROM readings
                ORDER BY date DESC, updated_at DESC, id DESC
                """
            ).fetchall()
            return [self._reading_dict(row) for row in rows]

    def get_latest_reading(self) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT * FROM readings
                ORDER BY date DESC, updated_at DESC, id DESC
                LIMIT 1
                """
            ).fetchone()
            return self._reading_dict(row) if row is not None else None

    def create_reading(self, data: dict[str, Any]) -> dict[str, Any]:
        values = self._values(data, creating=True)
        now = self._now()
        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO readings (
                    date, meter_0788, meter_0374, gas, note, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    values["date"],
                    values["meter_0788"],
                    values["meter_0374"],
                    values["gas"],
                    values["note"],
                    now,
                    now,
                ),
            )
            row = connection.execute(
                "SELECT * FROM readings WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
            return self._reading_dict(row)

    def update_reading(
        self, reading_id: Any, data: dict[str, Any]
    ) -> dict[str, Any]:
        reading_id = self._identifier(reading_id)
        values = self._values(data, creating=False)
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM readings WHERE id = ?", (reading_id,)
            ).fetchone()
            if row is None:
                raise LookupError("reading_not_found")
            if values:
                values["updated_at"] = self._now()
                assignments = ", ".join(f"{field} = ?" for field in values)
                connection.execute(
                    f"UPDATE readings SET {assignments} WHERE id = ?",
                    (*values.values(), reading_id),
                )
                row = connection.execute(
                    "SELECT * FROM readings WHERE id = ?", (reading_id,)
                ).fetchone()
            return self._reading_dict(row)

    def delete_reading(self, reading_id: Any, confirm: bool = False) -> dict[str, Any]:
        if confirm is not True:
            raise ValueError("confirmation_required")
        reading_id = self._identifier(reading_id)
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM readings WHERE id = ?", (reading_id,)
            ).fetchone()
            if row is None:
                raise LookupError("reading_not_found")
            connection.execute("DELETE FROM readings WHERE id = ?", (reading_id,))
            return {"id": reading_id, "action": "deleted"}
