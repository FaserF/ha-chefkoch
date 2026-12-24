"""Config & options flow for the Chefkoch integration.

Navigation (options):

* Sensors -> add / edit / remove sensors, choose which default sensors exist
* Default filters -> meal type, diet, time, rating, keywords, ... (global)
* Recipe sources -> primary provider, fallbacks, API keys
* Weather & seasonal specials
* Update interval
"""

import logging
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .config_flow_base import BaseConfigFlow, BaseOptionsFlow
from .const import DEFAULT_SENSORS, DEFAULT_UPDATE_INTERVAL, DOMAIN
from .engine import DEFAULT_GLOBAL_FILTERS
from .filters import (
    MEAL_TYPES,
    parse_list,
)
from .providers import DEFAULT_PROVIDER_ORDER, PROVIDER_LABELS

_LOGGER = logging.getLogger(__name__)

# Suggested values for the free-form "categories" filter (matched against the
# recipe's category breadcrumb / cuisine, so any text is allowed as well).
CATEGORY_SUGGESTIONS = [
    "Auflauf",
    "Suppen",
    "Eintopf",
    "Pasta",
    "Salat",
    "Fisch",
    "Gemüse",
    "Fingerfood",
    "Snacks und kleine Gerichte",
    "Deutschland",
    "Italien",
    "Frankreich",
    "Spanien",
    "Griechenland",
    "Türkei",
    "Asien",
    "Indien",
    "Amerika",
    "Mexiko",
    "Afrika",
]

from .flows.filter_fields import (  # noqa: E402
    _clean,
    _field,
    _select,
    advanced_filter_fields,
    basic_filter_fields,
)


class ChefkochConfigFlow(BaseConfigFlow, domain=DOMAIN):  # type: ignore
    VERSION = 1

    async def async_step_user(self, user_input: Any = None) -> Any:
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if user_input is not None:
            selected = user_input.get("default_sensors")
            sensors = (
                [s for s in DEFAULT_SENSORS if s["id"] in selected]
                if selected is not None
                else list(DEFAULT_SENSORS)
            )
            options: dict[str, Any] = {
                "sensors": sensors,
                "update_interval": user_input.get(
                    "update_interval", DEFAULT_UPDATE_INTERVAL
                ),
                "filters": {
                    "meal_type": user_input.get(
                        "meal_type", DEFAULT_GLOBAL_FILTERS["meal_type"]
                    )
                },
            }
            return await self.async_finish_with_privacy(
                title="Chefkoch", data={}, options=options
            )

        data_schema = vol.Schema(
            {
                vol.Optional(
                    "update_interval", default=DEFAULT_UPDATE_INTERVAL
                ): vol.All(vol.Coerce(int), vol.Range(min=1)),
                vol.Optional(
                    "meal_type", default=DEFAULT_GLOBAL_FILTERS["meal_type"]
                ): _select(MEAL_TYPES, "meal_type"),
                vol.Optional(
                    "default_sensors", default=[s["id"] for s in DEFAULT_SENSORS]
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=s["id"], label=s["name"])
                            for s in DEFAULT_SENSORS
                        ],
                        multiple=True,
                        mode=selector.SelectSelectorMode.LIST,
                    )
                ),
            }
        )
        return self.async_show_form(step_id="user", data_schema=data_schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: Any) -> Any:
        return ChefkochOptionsFlowHandler(config_entry)


from .flows.sensor_options import (  # noqa: E402
    SensorOptionsMixin,
)


class ChefkochOptionsFlowHandler(SensorOptionsMixin, BaseOptionsFlow):
    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        super().__init__()
        self._config_entry = config_entry
        self.current_sensors: list[dict[str, Any]] = [
            dict(s) for s in config_entry.options.get("sensors", [])
        ]
        self.sensor_to_edit_id: str | None = None
        self.data = dict(config_entry.options)
        self.search_query = ""
        self.suggestions: list[str] = []
        self._draft: dict[str, Any] = {}
        self._editing = False
        self._filters_draft: dict[str, Any] = {}

    # ------------------------------------------------------------------ menus
    async def async_step_init(self, user_input: Any = None) -> Any:
        return self.async_show_menu(
            step_id="init",
            menu_options=[
                "sensors",
                "filters",
                "providers",
                "configure_weather",
                "update_interval",
            ],
        )

    async def async_step_sensors(self, user_input: Any = None) -> Any:
        menu_options = ["add_sensor", "default_sensors"]
        if self.current_sensors:
            menu_options.extend(["edit_sensor", "remove_sensor"])
        return self.async_show_menu(step_id="sensors", menu_options=menu_options)

    def _save(self) -> Any:
        self.data["sensors"] = self.current_sensors
        return self.async_create_entry(title="", data=self.data)

    # -------------------------------------------------------- default sensors
    async def async_step_default_sensors(self, user_input: Any = None) -> Any:
        """Choose which of the built-in sensors should exist."""
        default_ids = [s["id"] for s in DEFAULT_SENSORS]
        present = [s["id"] for s in self.current_sensors if s["id"] in default_ids]
        if user_input is not None:
            wanted = set(user_input.get("default_sensors", []))
            by_id = {s["id"]: s for s in self.current_sensors}
            kept_custom = [
                s for s in self.current_sensors if s["id"] not in default_ids
            ]
            defaults = [
                by_id.get(d["id"], dict(d))
                for d in DEFAULT_SENSORS
                if d["id"] in wanted
            ]
            self.current_sensors = defaults + kept_custom
            return self._save()

        return self.async_show_form(
            step_id="default_sensors",
            data_schema=vol.Schema(
                {
                    vol.Optional("default_sensors", default=present): (
                        selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[
                                    selector.SelectOptionDict(
                                        value=s["id"], label=s["name"]
                                    )
                                    for s in DEFAULT_SENSORS
                                ],
                                multiple=True,
                                mode=selector.SelectSelectorMode.LIST,
                            )
                        )
                    )
                }
            ),
            last_step=True,
        )

    # ------------------------------------------------------- global settings
    async def async_step_update_interval(self, user_input: Any = None) -> Any:
        """Handle update interval setup."""
        if user_input is not None:
            self.data["update_interval"] = user_input["update_interval"]
            return self.async_create_entry(title="", data=self.data)

        return self.async_show_form(
            step_id="update_interval",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        "update_interval",
                        default=self.data.get(
                            "update_interval", DEFAULT_UPDATE_INTERVAL
                        ),
                    ): vol.All(vol.Coerce(int), vol.Range(min=1)),
                }
            ),
        )

    async def async_step_configure_weather(self, user_input: Any = None) -> Any:
        """Configure weather and seasonal specials."""
        from .recipe_fetcher import SEASONAL_MODES

        if user_input is not None:
            self.data["weather_seasonal_mode"] = user_input.get(
                "weather_seasonal_mode", "auto"
            )
            self.data["include_holiday_specials"] = user_input.get(
                "include_holiday_specials", True
            )
            self.data["weather_entity"] = user_input.get("weather_entity", "")
            return self.async_create_entry(title="", data=self.data)

        schema = vol.Schema(
            {
                vol.Required(
                    "weather_seasonal_mode",
                    default=self.data.get("weather_seasonal_mode", "auto"),
                ): _select(SEASONAL_MODES, "seasonal_mode"),
                vol.Required(
                    "include_holiday_specials",
                    default=self.data.get("include_holiday_specials", True),
                ): bool,
                _field("weather_entity", self.data.get("weather_entity")): (
                    selector.EntitySelector(
                        selector.EntitySelectorConfig(domain="weather")
                    )
                ),
            }
        )
        return self.async_show_form(step_id="configure_weather", data_schema=schema)

    async def async_step_providers(self, user_input: Any = None) -> Any:
        """Choose recipe sources, their order (primary + fallbacks) and API keys."""
        errors: dict[str, str] = {}
        current = parse_list(self.data.get("providers")) or list(DEFAULT_PROVIDER_ORDER)
        if user_input is not None:
            primary = user_input.get("primary_provider", current[0])
            fallbacks = [
                p
                for p in parse_list(user_input.get("fallback_providers"))
                if p != primary
            ]
            api_key = str(user_input.get("spoonacular_api_key") or "").strip()
            if "spoonacular" in [primary, *fallbacks] and not api_key:
                errors["base"] = "api_key_required"
            else:
                self.data["providers"] = [primary, *fallbacks]
                if api_key:
                    self.data["spoonacular_api_key"] = api_key
                else:
                    self.data.pop("spoonacular_api_key", None)
                return self.async_create_entry(title="", data=self.data)
            current = [primary, *fallbacks]

        providers = list(PROVIDER_LABELS)
        schema = vol.Schema(
            {
                vol.Required("primary_provider", default=current[0]): _select(
                    providers, "provider"
                ),
                vol.Optional("fallback_providers", default=current[1:]): _select(
                    providers, "provider", multiple=True
                ),
                _field(
                    "spoonacular_api_key", self.data.get("spoonacular_api_key")
                ): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                ),
            }
        )
        return self.async_show_form(
            step_id="providers", data_schema=schema, errors=errors
        )

    async def async_step_filters(self, user_input: Any = None) -> Any:
        """Global default filters (basic)."""
        if user_input is not None:
            self._filters_draft = _clean(user_input)
            return await self.async_step_filters_advanced()

        values = self.data.get("filters", DEFAULT_GLOBAL_FILTERS)
        return self.async_show_form(
            step_id="filters",
            data_schema=vol.Schema(basic_filter_fields(values, sticky_meal=True)),
        )

    async def async_step_filters_advanced(self, user_input: Any = None) -> Any:
        """Global default filters (keywords, ingredients, categories)."""
        if user_input is not None:
            self.data["filters"] = {**self._filters_draft, **_clean(user_input)}
            return self.async_create_entry(title="", data=self.data)

        values = {**self.data.get("filters", {}), **self._filters_draft}
        return self.async_show_form(
            step_id="filters_advanced",
            data_schema=vol.Schema(advanced_filter_fields(values)),
            last_step=True,
        )
