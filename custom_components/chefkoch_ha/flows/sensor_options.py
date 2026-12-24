"""Sensor add/edit/remove and per-sensor filter steps for Chefkoch options flow."""

from __future__ import annotations

import logging
import uuid
from typing import Any

import voluptuous as vol
from homeassistant.helpers import selector

from ..engine import RECIPE_TYPES
from ..filters import MEAL_TYPES
from ..providers import PROVIDER_LABELS
from ..recipe_fetcher import _fetch_api_suggestions
from .filter_fields import (
    _clean,
    _field,
    _normalized,
    _select,
    advanced_filter_fields,
    basic_filter_fields,
)

_LOGGER = logging.getLogger(__name__)

FILTER_BASIC_KEYS = [
    "meal_type",
    "diets",
    "max_total_minutes",
    "min_rating",
    "max_difficulty",
    "sort",
]
FILTER_ADVANCED_KEYS = [
    "include_keywords",
    "exclude_keywords",
    "exclude_ingredients",
    "categories",
    "exclude_categories",
    "max_calories",
]
LEGACY_FILTER_KEYS = ["properties", "health", "prep_times", "ratings", "countries"]
SENSOR_FORM_KEYS = ["search_query", "provider", "meal_type"]


class SensorOptionsMixin:
    """Mixin providing sensor CRUD and per-sensor filter steps."""

    hass: Any
    current_sensors: list[dict[str, Any]]
    sensor_to_edit_id: str | None
    search_query: str
    suggestions: list[str]
    _draft: dict[str, Any]
    _editing: bool

    async def async_step_add_sensor(self, user_input: Any = None) -> Any:
        """Step 1: Ask for search keyword to get suggestions or skip."""
        if user_input is not None:
            self.search_query = user_input.get("search_query", "").strip()
            if self.search_query:
                try:
                    result = await self.hass.async_add_executor_job(
                        _fetch_api_suggestions, self.search_query
                    )
                    self.suggestions = (
                        result.get("suggestions", [])
                        if isinstance(result, dict)
                        else list(result or [])
                    )
                    if self.suggestions:
                        return await self.async_step_add_sensor_suggestions()
                except (AttributeError, ValueError, KeyError, TypeError) as err:
                    _LOGGER.error("Error fetching suggestions: %s", err)

            return await self.async_step_add_sensor_form()

        return self.async_show_form(  # type: ignore[attr-defined]
            step_id="add_sensor",
            data_schema=vol.Schema({vol.Optional("search_query"): str}),
        )

    async def async_step_add_sensor_suggestions(self, user_input: Any = None) -> Any:
        """Step 2: Choose from suggestions."""
        if user_input is not None:
            choice = user_input.get("suggestion")
            if choice != "Manual Entry":
                self.search_query = choice
            return await self.async_step_add_sensor_form()

        options = self.suggestions + ["Manual Entry"]
        return self.async_show_form(  # type: ignore[attr-defined]
            step_id="add_sensor_suggestions",
            data_schema=vol.Schema({vol.Required("suggestion"): vol.In(options)}),
        )

    def _sensor_form_schema(
        self, values: dict[str, Any], *, with_type: bool
    ) -> vol.Schema:
        fields: dict[Any, Any] = {
            vol.Required("name", default=values.get("name", "")): str
        }
        if with_type:
            fields[vol.Required("type", default=values.get("type", "search"))] = (
                _select(RECIPE_TYPES, "sensor_type")
            )
        fields[_field("search_query", values.get("search_query"))] = str
        fields[_field("provider", values.get("provider"))] = _select(
            ["auto", *PROVIDER_LABELS], "provider"
        )
        fields[_field("meal_type", _normalized(values).get("meal_type"))] = _select(
            MEAL_TYPES, "meal_type"
        )
        fields[vol.Optional("configure_filters", default=False)] = bool
        return vol.Schema(fields)

    async def async_step_add_sensor_form(self, user_input: Any = None) -> Any:
        """Step 3: Sensor basics (name, type, query, source, meal type)."""
        if user_input is not None:
            data = _clean(user_input)
            go_filters = data.pop("configure_filters", False)
            if data.get("provider") == "auto":
                data.pop("provider")
            self._editing = False
            self._draft = {
                "id": str(uuid.uuid4()),
                "type": data.pop("type", "search"),
                **data,
            }
            if go_filters:
                return await self.async_step_sensor_filters()
            self.current_sensors = [*self.current_sensors, self._draft]
            return self._save()  # type: ignore[attr-defined]

        return self.async_show_form(  # type: ignore[attr-defined]
            step_id="add_sensor_form",
            data_schema=self._sensor_form_schema(
                {"search_query": self.search_query}, with_type=True
            ),
            last_step=True,
        )

    async def async_step_edit_sensor(self, user_input: Any = None) -> Any:
        custom_sensors = {s["id"]: s["name"] for s in self.current_sensors}
        if not custom_sensors:
            return self.async_abort(reason="no_custom_sensors")  # type: ignore[attr-defined]
        if user_input is not None:
            self.sensor_to_edit_id = user_input["sensor_id"]
            return await self.async_step_edit_sensor_form()
        return self.async_show_form(  # type: ignore[attr-defined]
            step_id="edit_sensor",
            data_schema=vol.Schema({vol.Required("sensor_id"): vol.In(custom_sensors)}),
        )

    def _sensor_to_edit(self) -> dict[str, Any] | None:
        return next(
            (s for s in self.current_sensors if s["id"] == self.sensor_to_edit_id), None
        )

    async def async_step_edit_sensor_form(self, user_input: Any = None) -> Any:
        sensor = self._sensor_to_edit()
        if not sensor:
            return self.async_abort(reason="no_sensors")  # type: ignore[attr-defined]

        if user_input is not None:
            data = _clean(user_input)
            go_filters = data.pop("configure_filters", False)
            if data.get("provider") == "auto":
                data.pop("provider")
            for key in ["name", *SENSOR_FORM_KEYS]:
                sensor.pop(key, None)
            sensor.update(data)
            self._editing = True
            self._draft = sensor
            if go_filters:
                return await self.async_step_sensor_filters()
            return self._save()  # type: ignore[attr-defined]

        return self.async_show_form(  # type: ignore[attr-defined]
            step_id="edit_sensor_form",
            data_schema=self._sensor_form_schema(sensor, with_type=False),
            last_step=True,
        )

    async def async_step_sensor_filters(self, user_input: Any = None) -> Any:
        """Detailed filters for one sensor (overrides the global defaults)."""
        if user_input is not None:
            for key in [*FILTER_BASIC_KEYS, *FILTER_ADVANCED_KEYS, *LEGACY_FILTER_KEYS]:
                if key != "meal_type":
                    self._draft.pop(key, None)
            self._draft.update(_clean(user_input))
            if not self._editing:
                self.current_sensors = [*self.current_sensors, self._draft]
            return self._save()  # type: ignore[attr-defined]

        fields = {
            **basic_filter_fields(self._draft, include_meal=False),
            **advanced_filter_fields(self._draft),
        }
        return self.async_show_form(  # type: ignore[attr-defined]
            step_id="sensor_filters", data_schema=vol.Schema(fields), last_step=True
        )

    async def async_step_remove_sensor(self, user_input: Any = None) -> Any:
        custom_sensors = {s["id"]: s["name"] for s in self.current_sensors}
        if not custom_sensors:
            return self.async_abort(reason="no_custom_sensors")  # type: ignore[attr-defined]
        if user_input is not None:
            sensors_to_remove = user_input["sensors_to_remove"]
            self.current_sensors = [
                s for s in self.current_sensors if s["id"] not in sensors_to_remove
            ]
            return self._save()  # type: ignore[attr-defined]
        return self.async_show_form(  # type: ignore[attr-defined]
            step_id="remove_sensor",
            data_schema=vol.Schema(
                {
                    vol.Required("sensors_to_remove"): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[
                                selector.SelectOptionDict(value=k, label=v)
                                for k, v in custom_sensors.items()
                            ],
                            multiple=True,
                            mode=selector.SelectSelectorMode.LIST,
                        )
                    )
                }
            ),
            last_step=True,
        )
