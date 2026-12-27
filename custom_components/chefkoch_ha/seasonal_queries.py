"""Seasonal and weather-aware recipe query helpers for Chefkoch."""

from __future__ import annotations

import contextlib
import logging
import random
from collections.abc import Callable
from datetime import datetime
from typing import Any

_LOGGER = logging.getLogger(__name__)

SEASONAL_MODES = [
    "auto",
    "halloween",
    "christmas",
    "silvester",
    "winter",
    "easter",
    "summer",
    "autumn",
    "weather_only",
]



def _get_seasonal_specials(now: datetime | None = None) -> tuple[list[str], str]:
    """Determine seasonal keywords and category label based on date and specials."""
    current = now or datetime.now()
    month = current.month
    day = current.day

    # 1. Holiday / Date-specific special windows
    if (month == 10 and day >= 15) or (month == 11 and day <= 2):
        return [
            "halloween",
            "kürbissuppe",
            "kürbis",
            "herbstgerichte",
            "halloween fingerfood",
            "halloween kuchen",
        ], "Halloween & Herbst-Specials"
    if month == 12:
        if day <= 26:
            return [
                "weihnachten",
                "weihnachtsbraten",
                "plätzchen",
                "wintergerichte",
                "lebkuchen",
                "festmenü",
            ], "Weihnachtliche Festküche"
        return [
            "silvester",
            "raclette",
            "fondue",
            "fingerfood",
            "party snacks",
        ], "Silvester & Party-Specials"
    if month == 1 and day <= 2:
        return ["silvester", "neujahr", "katerfrühstück", "suppe"], "Neujahrs-Specials"
    if (month == 3 and day >= 15) or (month == 4 and day <= 25):
        return [
            "ostern",
            "osterbrot",
            "bärlauch",
            "spargel",
            "frühling",
            "frühlingssalat",
        ], "Frühling & Oster-Küche"

    # 2. Season-based defaults
    if month in (6, 7, 8):
        return [
            "sommersalat",
            "wraps",
            "grillen",
            "sommerrollen",
            "leichte sommerküche",
            "sommer bowl",
        ], "Sommerlich leicht & Grillen"
    if month in (12, 1, 2):
        return [
            "eintopf",
            "auflauf",
            "gulasch",
            "wintergerichte",
            "schmorgericht",
            "wärmende suppe",
        ], "Winterlich deftig"
    if month in (9, 10, 11):
        return [
            "herbstgerichte",
            "kürbissuppe",
            "herbstsalat",
            "eintopf",
            "apfelkuchen",
            "pilzpfanne",
        ], "Herbstliche Wohlfühlküche"

    return [
        "schnelle gerichte",
        "pasta",
        "gemüsepfanne",
        "risotto",
        "quiche",
    ], "Frühlingshaft frisch"



def _get_weather_recipe_query(
    hass: Any = None,
    sensor_config: dict[str, Any] | None = None,
    options: dict[str, Any] | None = None,
    fetch_suggestions: Callable[[str], list[str]] = lambda _t: [],
) -> tuple[str, str]:
    """Determine an intelligent weather- or season-based recipe search query using Chefkoch API suggestions."""
    sensor_cfg = sensor_config or {}
    opts = options or {}
    mode = opts.get("weather_seasonal_mode") or sensor_cfg.get(
        "weather_seasonal_mode", "auto"
    )
    include_holidays = opts.get(
        "include_holiday_specials",
        sensor_cfg.get("include_holiday_specials", True),
    )

    # 1. Check for manual mode overrides from OptionsFlow
    if mode == "halloween":
        seed_terms = ["halloween", "kürbissuppe", "kürbis", "halloween fingerfood"]
        category_label = "Halloween & Grusel-Specials"
    elif mode == "christmas":
        seed_terms = [
            "weihnachten",
            "weihnachtsbraten",
            "plätzchen",
            "wintergerichte",
            "lebkuchen",
        ]
        category_label = "Weihnachtliche Festküche"
    elif mode == "silvester":
        seed_terms = ["silvester", "raclette", "fondue", "fingerfood", "partysnacks"]
        category_label = "Silvester & Party-Specials"
    elif mode == "winter":
        seed_terms = [
            "eintopf",
            "auflauf",
            "gulasch",
            "wintergerichte",
            "schmorgericht",
        ]
        category_label = "Winterlich deftig"
    elif mode == "easter":
        seed_terms = ["ostern", "osterbrot", "bärlauch", "spargel", "frühling"]
        category_label = "Frühling & Oster-Küche"
    elif mode == "summer":
        seed_terms = [
            "sommersalat",
            "wraps",
            "grillen",
            "sommerrollen",
            "leichte sommerküche",
        ]
        category_label = "Sommerlich leicht & Grillen"
    elif mode == "autumn":
        seed_terms = [
            "herbstgerichte",
            "kürbissuppe",
            "herbstsalat",
            "eintopf",
            "apfelkuchen",
        ]
        category_label = "Herbstliche Wohlfühlküche"
    else:
        # Automatic mode: evaluate weather temperature AND calendar/holiday windows
        temperature: float | None = None
        condition: str = ""

        # Inspect HA weather entities
        if hass and hasattr(hass, "states"):
            configured_entity = opts.get("weather_entity") or sensor_cfg.get(
                "weather_entity"
            )
            entities_to_check = [configured_entity] if configured_entity else []

            try:
                for state_obj in hass.states.async_all():
                    eid = state_obj.entity_id
                    if (
                        eid.startswith("weather.")
                        or "weather_" in eid
                        or "_forecast" in eid
                    ):
                        entities_to_check.append(eid)
            except Exception as err:
                _LOGGER.debug("Could not inspect hass states: %s", err)

            for eid in entities_to_check:
                st = hass.states.get(eid)
                if not st or st.state in ("unavailable", "unknown"):
                    continue
                attrs = st.attributes or {}
                temp_val = attrs.get("temperature")
                if temp_val is not None:
                    with contextlib.suppress(ValueError, TypeError):
                        temperature = float(temp_val)
                        condition = str(st.state).lower()
                        break

        # Check calendar/holiday specials if enabled
        seasonal_terms, seasonal_label = (
            _get_seasonal_specials()
            if include_holidays and mode != "weather_only"
            else ([], "")
        )

        if temperature is not None:
            if temperature >= 22.0 or condition in ("sunny", "clear", "exceptional"):
                temp_terms = ["sommersalat", "wraps", "sommer", "grillen", "bowl"]
                temp_label = "Sommerlich leicht"
            elif temperature <= 12.0 or condition in (
                "rainy",
                "pouring",
                "snowy",
                "snowy-rainy",
                "hail",
                "windy",
            ):
                temp_terms = ["eintopf", "auflauf", "suppe", "gulasch", "schmorgericht"]
                temp_label = "Wärmend & Deftig"
            else:
                temp_terms = [
                    "schnelle gerichte",
                    "pasta",
                    "quiche",
                    "risotto",
                    "gemüse",
                ]
                temp_label = "Frisch & Ausgewogen"

            if seasonal_terms and mode != "weather_only":
                seed_terms = list(seasonal_terms) + temp_terms
                category_label = temp_label
            else:
                seed_terms = temp_terms
                category_label = temp_label
        else:
            seed_terms, category_label = (
                (seasonal_terms, seasonal_label)
                if seasonal_terms
                else (
                    ["schnelle gerichte", "pasta", "gemüsepfanne", "risotto"],
                    "Frisch & Ausgewogen",
                )
            )

    # 2. Dynamically enrich query with real-time Chefkoch search suggestions
    candidate_queries: list[str] = list(seed_terms)

    # Fetch live trending suggestions from Chefkoch API
    trending = fetch_suggestions("")
    if trending:
        candidate_queries.extend(trending)

    # Fetch suggestions for a chosen seed term
    selected_seed = random.choice(seed_terms)
    seed_suggestions = fetch_suggestions(selected_seed)
    if seed_suggestions:
        candidate_queries.extend(seed_suggestions)

    final_query = (
        random.choice(candidate_queries) if candidate_queries else selected_seed
    )
    return final_query, category_label

