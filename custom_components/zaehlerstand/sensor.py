from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfEnergy, UnitOfVolume
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, SIGNAL_READINGS_UPDATED
from .storage import ZaehlerstandStore

SENSOR_DEFINITIONS = {
    "meter_0788": (
        "Zählerstand 0788",
        SensorDeviceClass.ENERGY,
        UnitOfEnergy.KILO_WATT_HOUR,
    ),
    "meter_0374": (
        "Zählerstand 0374",
        SensorDeviceClass.ENERGY,
        UnitOfEnergy.KILO_WATT_HOUR,
    ),
    "gas": (
        "Zählerstand Gas",
        SensorDeviceClass.GAS,
        UnitOfVolume.CUBIC_METERS,
    ),
}


class ZaehlerstandSensor(SensorEntity):
    _attr_state_class = SensorStateClass.TOTAL

    def __init__(
        self,
        entry: ConfigEntry,
        store: ZaehlerstandStore,
        field: str,
        reading: dict[str, Any] | None,
    ) -> None:
        name, device_class, unit = SENSOR_DEFINITIONS[field]
        self._store = store
        self._field = field
        self._reading = reading
        self._refresh_generation = 0
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{field}"
        self._attr_device_class = device_class
        self._attr_native_unit_of_measurement = unit
        self._apply_reading()

    def _apply_reading(self) -> None:
        self._attr_native_value = (
            self._reading[self._field] if self._reading is not None else None
        )
        self._attr_extra_state_attributes = (
            {
                "date": self._reading["date"],
                "reading_id": self._reading["id"],
            }
            if self._reading is not None
            else {}
        )

    @callback
    def _handle_update(self) -> None:
        self._refresh_generation += 1
        generation = self._refresh_generation
        self.hass.async_create_task(self._async_refresh(generation))

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, SIGNAL_READINGS_UPDATED, self._handle_update
            )
        )

    async def _async_refresh(self, generation: int) -> None:
        reading = await self.hass.async_add_executor_job(
            self._store.get_latest_reading
        )
        if generation != self._refresh_generation:
            return
        self._reading = reading
        self._apply_reading()
        self.async_write_ha_state()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    store: ZaehlerstandStore = hass.data[DOMAIN]
    reading = await hass.async_add_executor_job(store.get_latest_reading)
    async_add_entities(
        [
            ZaehlerstandSensor(entry, store, field, reading)
            for field in SENSOR_DEFINITIONS
        ]
    )
