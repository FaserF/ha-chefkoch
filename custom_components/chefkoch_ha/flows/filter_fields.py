"""Config & options flow for the Chefkoch integration.

Navigation (options):

* Sensors -> add / edit / remove sensors, choose which default sensors exist
* Default filters -> meal type, diet, time, rating, keywords, ... (global)
* Recipe sources -> primary provider, fallbacks, API keys
* Weather & seasonal specials
* Update interval
"""

import logging
import uuid
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from ..config_flow_base import BaseConfigFlow, BaseOptionsFlow
from ..const import DEFAULT_SENSORS, DEFAULT_UPDATE_INTERVAL, DOMAIN
from ..engine import DEFAULT_GLOBAL_FILTERS, RECIPE_TYPES
from ..filters import (
    DIETS,
    DIFFICULTIES,
    MEAL_TYPES,
    SORT_MODES,
    RecipeFilter,
    parse_list,
)
from ..providers import DEFAULT_PROVIDER_ORDER, PROVIDER_LABELS
from ..recipe_fetcher import _fetch_api_suggestions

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

# Keys written by the filter forms (and legacy v3.1 keys that get migrated on save)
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



def _select(
    options: list[str],
    translation_key: str,
    *,
    multiple: bool = False,
    custom: bool = False,
) -> Any:
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=options,
            multiple=multiple,
            custom_value=custom,
            translation_key=translation_key,
            mode=selector.SelectSelectorMode.DROPDOWN,
        )
    )


def _number(min_: float, max_: float, step: float, unit: str | None = None) -> Any:
    config = selector.NumberSelectorConfig(
        min=min_,
        max=max_,
        step=step,
        mode=selector.NumberSelectorMode.BOX,
    )
    if unit:  # the selector schema rejects unit_of_measurement=None
        config["unit_of_measurement"] = unit
    return selector.NumberSelector(config)


def _words() -> Any:
    return selector.TextSelector(selector.TextSelectorConfig(multiple=True))


def _field(
    key: str, value: Any = None, *, required: bool = False, sticky: bool = False
) -> Any:
    """Schema key. ``sticky`` uses a default; otherwise a clearable suggestion."""
    marker = vol.Required if required else vol.Optional
    if value in (None, "", []):
        return marker(key)
    if sticky or required:
        return marker(key, default=value)
    return marker(key, description={"suggested_value": value})


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    """Drop empty values so cleared fields are really removed from storage."""
    return {k: v for k, v in user_input.items() if v not in (None, "", [])}


def _normalized(values: dict[str, Any]) -> dict[str, Any]:
    """Filter values (legacy keys migrated) used to pre-fill forms."""
    return RecipeFilter.from_dict(values).to_dict()


def basic_filter_fields(
    values: dict[str, Any], *, sticky_meal: bool = False, include_meal: bool = True
) -> dict[Any, Any]:
    """Form fields for the commonly used filters."""
    cur = _normalized(values)
    fields: dict[Any, Any] = {}
    if include_meal:
        fields[_field("meal_type", cur.get("meal_type"), sticky=sticky_meal)] = _select(
            MEAL_TYPES, "meal_type"
        )
    fields[_field("diets", cur.get("diets"))] = _select(DIETS, "diet", multiple=True)
    fields[_field("max_total_minutes", cur.get("max_total_minutes"))] = _number(
        5, 600, 5, "min"
    )
    fields[_field("min_rating", cur.get("min_rating"))] = _number(1, 5, 0.5)
    fields[_field("max_difficulty", cur.get("max_difficulty"))] = _select(
        DIFFICULTIES, "difficulty"
    )
    fields[_field("sort", cur.get("sort"))] = _select(SORT_MODES, "sort")
    return fields


def advanced_filter_fields(values: dict[str, Any]) -> dict[Any, Any]:
    """Form fields for keyword / ingredient / category filters."""
    cur = _normalized(values)
    return {
        _field("include_keywords", cur.get("include_keywords")): _words(),
        _field("exclude_keywords", cur.get("exclude_keywords")): _words(),
        _field("exclude_ingredients", cur.get("exclude_ingredients")): _words(),
        _field("categories", cur.get("categories")): _select(
            CATEGORY_SUGGESTIONS, "category", multiple=True, custom=True
        ),
        _field("exclude_categories", cur.get("exclude_categories")): _select(
            CATEGORY_SUGGESTIONS, "category", multiple=True, custom=True
        ),
        _field("max_calories", cur.get("max_calories")): _number(50, 3000, 50, "kcal"),
    }


