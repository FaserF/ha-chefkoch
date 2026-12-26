"""Diagnostics support for Chefkoch."""

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN

TO_REDACT: set[str] = {
    "api_key",
    "token",
    "password",
    "secret",
    "email",
    "username",
    "host",
    "url",
    "ip",
    "ip_address",
}
ISSUE_KEYS_TO_REDACT: set[str] = {
    "api_key",
    "token",
    "password",
    "secret",
    "email",
    "username",
    "host",
    "url",
    "ip",
    "ip_address",
    "phone",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]

    return {
        "entry": async_redact_data(entry.as_dict(), TO_REDACT),
        "coordinator_data": async_redact_data(coordinator.data, TO_REDACT),
    }
