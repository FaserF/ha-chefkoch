"""Service tests for Chefkoch HA integration."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from custom_components.chefkoch_ha import async_setup_entry

from . import mock_ha  # noqa: F401


@pytest.fixture
def mock_hass():
    hass = MagicMock()
    hass.data = {}
    hass.config_entries = MagicMock()
    hass.config_entries.async_forward_entry_setups = AsyncMock(return_value=True)
    hass.config_entries.async_unload_platforms = AsyncMock(return_value=True)
    hass.config_entries.async_reload = AsyncMock()

    async def _run_executor(func, *args):
        return func(*args)

    hass.async_add_executor_job = AsyncMock(side_effect=_run_executor)
    return hass


@pytest.fixture(autouse=True)
def no_network_recipes():
    """Never hit the real recipe APIs unless a test patches the engine itself."""
    with patch(
        "custom_components.chefkoch_ha.async_get_recipes",
        new=AsyncMock(return_value=[]),
    ):
        yield


@pytest.fixture
def mock_config_entry():
    entry = MagicMock()
    entry.entry_id = "test_entry_id"
    entry.options = {
        "sensors": [{"id": "test_sensor", "type": "search", "name": "Test"}],
        "update_interval": 12,
    }
    entry.add_update_listener = MagicMock()
    return entry


def test_scale_ingredient():
    """Test scaling numeric quantities in ingredient string."""
    from custom_components.chefkoch_ha import _scale_ingredient

    assert _scale_ingredient("400 g Spaghetti", 0.5) == "200 g Spaghetti"
    assert _scale_ingredient("150 g Pancetta", 2.0) == "300 g Pancetta"
    assert _scale_ingredient("--- Hauptzutaten ---", 2.0) == "--- Hauptzutaten ---"
    assert _scale_ingredient("Salz und Pfeffer", 2.0) == "Salz und Pfeffer"


@pytest.mark.asyncio
async def test_add_to_shopping_list_scaled(mock_hass, mock_config_entry):
    """Test add_to_shopping_list service with servings scaling."""
    mock_state = MagicMock()
    mock_state.attributes = {
        "ingredients": ["400 g Spaghetti", "150 g Pancetta"],
        "servings": "4 Port.",
    }
    mock_hass.states.get.return_value = mock_state
    mock_hass.services.async_call = AsyncMock()

    await async_setup_entry(mock_hass, mock_config_entry)

    handler = None
    for call in mock_hass.services.async_register.call_args_list:
        if call[0][1] == "add_to_shopping_list":
            handler = call[0][2]
            break

    assert handler is not None

    service_call = MagicMock()
    service_call.data = {"entity_id": "sensor.chefkoch_test", "servings": 2}
    await handler(service_call)

    assert mock_hass.services.async_call.call_count == 2
    mock_hass.services.async_call.assert_any_call(
        "shopping_list", "add_item", {"name": "200 g Spaghetti"}
    )
    mock_hass.services.async_call.assert_any_call(
        "shopping_list", "add_item", {"name": "75 g Pancetta"}
    )


def _get_handler(mock_hass, name):
    for call in mock_hass.services.async_register.call_args_list:
        if call[0][1] == name:
            return call[0][2]
    return None


def _recipe(n, **extra):
    return {
        "title": f"Rezept {n}",
        "url": f"https://www.chefkoch.de/rezepte/{n}/",
        "category": "Wärmend & Deftig",
        "status": "success",
        **extra,
    }


@pytest.mark.asyncio
async def test_generate_meal_plan(mock_hass, mock_config_entry):
    """Test generate_meal_plan service fires event with meal plan entries."""
    await async_setup_entry(mock_hass, mock_config_entry)
    handler = _get_handler(mock_hass, "generate_meal_plan")
    assert handler is not None

    service_call = MagicMock()
    service_call.data = {"days": 2, "query": "Pasta"}
    results = iter([[_recipe(1)], [_recipe(2)]])

    with patch(
        "custom_components.chefkoch_ha.async_get_recipes",
        new=AsyncMock(side_effect=lambda *a, **k: next(results)),
    ) as mock_get:
        res = await handler(service_call)

    event_name, event_data = mock_hass.bus.async_fire.call_args[0]
    assert event_name == "chefkoch_meal_plan_generated"
    assert event_data["days"] == 2
    assert event_data["query"] == "Pasta"
    assert len(event_data["meal_plan"]) == 2
    assert event_data["meal_plan"][0]["day"] == "1"
    assert event_data["meal_plan"][0]["title"] == "Rezept 1"
    assert len(res["meal_plan"]) == 2
    assert mock_get.call_args.kwargs["exclude_urls"] == {_recipe(1)["url"]}
    assert mock_get.call_args.kwargs["overrides"] == {"query": "Pasta"}


@pytest.mark.asyncio
async def test_get_recipe_service(mock_hass, mock_config_entry):
    """Test chefkoch_ha.get_recipe returns recipe data and forwards filters."""
    await async_setup_entry(mock_hass, mock_config_entry)
    handler = _get_handler(mock_hass, "get_recipe")
    assert handler is not None

    service_call = MagicMock()
    service_call.data = {
        "recipe_type": "weather",
        "meal_type": "main",
        "exclude_keywords": ["Kuchen"],
        "providers": ["chefkoch", "themealdb"],
    }
    recipe = _recipe(9, weather_category="Herbstlich wärmend")

    with patch(
        "custom_components.chefkoch_ha.async_get_recipes",
        new=AsyncMock(return_value=[recipe]),
    ) as mock_get:
        res = await handler(service_call)

    kwargs = mock_get.call_args.kwargs
    assert kwargs["recipe_type"] == "weather"
    assert kwargs["overrides"] == {"meal_type": "main", "exclude_keywords": ["Kuchen"]}
    assert kwargs["providers"] == ["chefkoch", "themealdb"]
    assert res["recipe"]["title"] == "Rezept 9"
    assert res["recipe"]["weather_category"] == "Herbstlich wärmend"
    assert res["count"] == 1


@pytest.mark.asyncio
async def test_search_recipes_service(mock_hass, mock_config_entry):
    """search_recipes returns a list plus formatted messages."""
    await async_setup_entry(mock_hass, mock_config_entry)
    handler = _get_handler(mock_hass, "search_recipes")
    service_call = MagicMock()
    service_call.data = {"query": "Suppe", "count": 2, "max_total_minutes": 30}

    with patch(
        "custom_components.chefkoch_ha.async_get_recipes",
        new=AsyncMock(return_value=[_recipe(1), _recipe(2)]),
    ) as mock_get:
        res = await handler(service_call)

    assert mock_get.call_args.kwargs["count"] == 2
    assert mock_get.call_args.kwargs["overrides"]["max_total_minutes"] == 30
    assert len(res["recipes"]) == 2
    assert "[Rezept 1](https://www.chefkoch.de/rezepte/1/)" in res["message_markdown"]


@pytest.mark.asyncio
async def test_get_recommendations_service(mock_hass, mock_config_entry):
    """get_recommendations returns N distinct recipes and one-line-per-recipe text."""
    await async_setup_entry(mock_hass, mock_config_entry)
    handler = _get_handler(mock_hass, "get_recommendations")
    assert handler is not None

    service_call = MagicMock()
    service_call.data = {"header": "Heute?", "meal_type": "main"}
    results = iter([[_recipe(1)], [_recipe(2)], [_recipe(3)]])

    with patch(
        "custom_components.chefkoch_ha.async_get_recipes",
        new=AsyncMock(side_effect=lambda *a, **k: next(results)),
    ) as mock_get:
        res = await handler(service_call)

    types = [c.kwargs["recipe_type"] for c in mock_get.call_args_list]
    assert types[0] == "weather"
    assert types[1] in ("vegan", "vegetarian")
    assert types[2] == "weather"
    assert [res["recipe_1"]["title"], res["recipe_2"]["title"]] == [
        "Rezept 1",
        "Rezept 2",
    ]
    assert len(res["recipes"]) == 3
    lines = res["message_html"].split("\n")
    assert lines[0] == "Heute?"
    assert lines[2].startswith(
        '1️⃣ <a href="https://www.chefkoch.de/rezepte/1/">Rezept 1</a>'
    )
    assert len(lines) == 5
