from __future__ import annotations

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url, remove_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN, STORAGE_FILENAME, VERSION
from .storage import ZaehlerstandStore
from .websocket_api import (
    async_register_zaehlerstand_commands,
    async_unregister_zaehlerstand_commands,
)

STATIC_URL = f"/{DOMAIN}"
STATIC_DIR = Path(__file__).parent / "www"
SCRIPT_URLS = tuple(
    f"{STATIC_URL}/{filename}?v={VERSION}"
    for filename in ("zaehlerstand-card.js",)
)
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = ["sensor"]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    await hass.http.async_register_static_paths(
        [StaticPathConfig(STATIC_URL, str(STATIC_DIR), False)]
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    database_path = hass.config.path(".storage", STORAGE_FILENAME)
    store = await hass.async_add_executor_job(ZaehlerstandStore, database_path)
    hass.data[DOMAIN] = store
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    async_register_zaehlerstand_commands(hass, store)
    for url in SCRIPT_URLS:
        add_extra_js_url(hass, url)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if not unload_ok:
        return False
    async_unregister_zaehlerstand_commands(hass)
    hass.data.pop(DOMAIN, None)
    for url in SCRIPT_URLS:
        remove_extra_js_url(hass, url)
    return True
