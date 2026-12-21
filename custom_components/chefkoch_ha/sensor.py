from typing import Any

"""Sensor platform for Chefkoch."""

import html
import logging

from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
)

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: Any, entry: Any, async_add_entities: Any) -> None:
    """Set up the Chefkoch sensor platform."""
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]

    sensors = entry.options.get("sensors", [])
    if not sensors:
        _LOGGER.warning("No sensors configured for Chefkoch integration.")
        return

    entities = [ChefkochSensor(coordinator, sensor_config) for sensor_config in sensors]
    async_add_entities(entities)


class ChefkochSensor(CoordinatorEntity, SensorEntity):
    """Representation of a Chefkoch sensor."""

    def __init__(self, coordinator: DataUpdateCoordinator, sensor_config: dict):
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.sensor_config = sensor_config

        name = sensor_config["name"]

        if not name.lower().startswith("chefkoch"):
            self._attr_name = f"Chefkoch {name}"
        else:
            self._attr_name = name

        self._attr_icon = "mdi:chef-hat"
        self._attr_unique_id = f"chefkoch_{sensor_config['id']}"

    @property
    def device_info(self) -> DeviceInfo:
        """Return device information."""
        return DeviceInfo(
            identifiers={(DOMAIN, "chefkoch_recipes_device")},
            name="Recipes",
            manufacturer="Chefkoch",
            model="Recipes",
            configuration_url="https://www.chefkoch.de/",
        )

    @property
    def sensor_id(self) -> Any:
        """Return the unique id of the sensor config."""
        return self.sensor_config["id"]

    @property
    def native_value(self) -> Any:
        """Return the state of the sensor."""
        data = (self.coordinator.data or {}).get(self.sensor_id, {})
        return data.get("title", "unknown")

    @property
    def extra_state_attributes(self) -> Any:
        """Return the state attributes."""
        data = (self.coordinator.data or {}).get(self.sensor_id, {})

        attributes = {
            key: value
            for key, value in data.items()
            if value is not None and value != "" and value != []
        }
        title = attributes.pop("title", None)
        attributes.pop("status", None)

        # Ready-to-use links with the title as link text (for notifications)
        url = attributes.get("url")
        if title and url:
            attributes["link_markdown"] = f"[{title}]({url})"
            attributes["link_html"] = (
                f'<a href="{html.escape(str(url), quote=True)}">'
                f"{html.escape(str(title))}</a>"
            )

        return attributes
