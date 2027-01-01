from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components.websocket_api import (
    ActiveConnection,
    async_register_command,
    async_response,
    websocket_command,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_send

from .const import DOMAIN, SIGNAL_READINGS_UPDATED
from .storage import ZaehlerstandStore

COMMANDS = (
    "zaehlerstand/readings_list",
    "zaehlerstand/reading_create",
    "zaehlerstand/reading_update",
    "zaehlerstand/reading_delete",
)


def _send_error(
    connection: ActiveConnection, msg: dict[str, Any], err: Exception
) -> None:
    if isinstance(err, LookupError):
        code = "not_found"
    elif isinstance(err, ValueError):
        code = "invalid_data"
    else:
        code = "zaehlerstand_error"
    connection.send_error(msg["id"], code, str(err))


def _updated(hass: HomeAssistant) -> None:
    async_dispatcher_send(hass, SIGNAL_READINGS_UPDATED)


@websocket_command(
    {
        vol.Required("type"): "zaehlerstand/readings_list",
    }
)
@async_response
async def websocket_readings_list(
    hass: HomeAssistant, connection: ActiveConnection, msg: dict[str, Any]
) -> None:
    store: ZaehlerstandStore = hass.data[DOMAIN]
    try:
        result = await hass.async_add_executor_job(store.list_readings)
        connection.send_result(msg["id"], result)
    except Exception as err:
        _send_error(connection, msg, err)


@websocket_command(
    {
        vol.Required("type"): "zaehlerstand/reading_create",
        vol.Required("date"): str,
        vol.Required("meter_0788"): vol.Any(int, float),
        vol.Required("meter_0374"): vol.Any(int, float),
        vol.Required("gas"): vol.Any(int, float),
        vol.Optional("note"): vol.Any(None, str),
    }
)
@async_response
async def websocket_reading_create(
    hass: HomeAssistant, connection: ActiveConnection, msg: dict[str, Any]
) -> None:
    store: ZaehlerstandStore = hass.data[DOMAIN]
    try:
        result = await hass.async_add_executor_job(store.create_reading, msg)
        _updated(hass)
        connection.send_result(msg["id"], result)
    except Exception as err:
        _send_error(connection, msg, err)


@websocket_command(
    {
        vol.Required("type"): "zaehlerstand/reading_update",
        vol.Required("reading_id"): int,
        vol.Optional("date"): str,
        vol.Optional("meter_0788"): vol.Any(int, float),
        vol.Optional("meter_0374"): vol.Any(int, float),
        vol.Optional("gas"): vol.Any(int, float),
        vol.Optional("note"): vol.Any(None, str),
    }
)
@async_response
async def websocket_reading_update(
    hass: HomeAssistant, connection: ActiveConnection, msg: dict[str, Any]
) -> None:
    store: ZaehlerstandStore = hass.data[DOMAIN]
    try:
        result = await hass.async_add_executor_job(
            store.update_reading, msg["reading_id"], msg
        )
        _updated(hass)
        connection.send_result(msg["id"], result)
    except Exception as err:
        _send_error(connection, msg, err)


@websocket_command(
    {
        vol.Required("type"): "zaehlerstand/reading_delete",
        vol.Required("reading_id"): int,
        vol.Required("confirm"): bool,
    }
)
@async_response
async def websocket_reading_delete(
    hass: HomeAssistant, connection: ActiveConnection, msg: dict[str, Any]
) -> None:
    store: ZaehlerstandStore = hass.data[DOMAIN]
    try:
        result = await hass.async_add_executor_job(
            store.delete_reading, msg["reading_id"], msg["confirm"]
        )
        _updated(hass)
        connection.send_result(msg["id"], result)
    except Exception as err:
        _send_error(connection, msg, err)


def async_register_zaehlerstand_commands(
    hass: HomeAssistant, store: ZaehlerstandStore
) -> None:
    hass.data[DOMAIN] = store
    for handler in (
        websocket_readings_list,
        websocket_reading_create,
        websocket_reading_update,
        websocket_reading_delete,
    ):
        async_register_command(hass, handler)


def async_unregister_zaehlerstand_commands(hass: HomeAssistant) -> None:
    handlers = hass.data.get("websocket_api", {})
    for command in COMMANDS:
        handlers.pop(command, None)
