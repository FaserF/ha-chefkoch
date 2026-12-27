from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from custom_components.chefkoch_ha import (
    _fetch_recipe_url,
    async_setup_entry,
    async_unload_entry,
    async_update_data,
    extract_recipe_attributes,
    options_update_listener,
)
from custom_components.chefkoch_ha.const import DOMAIN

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


@pytest.mark.asyncio
async def test_setup_and_unload_entry(mock_hass, mock_config_entry):
    """Test setting up and unloading the integration."""
    with patch(
        "custom_components.chefkoch_ha.DataUpdateCoordinator"
    ) as mock_coordinator_cls:
        mock_coordinator = MagicMock()
        mock_coordinator.async_config_entry_first_refresh = AsyncMock()
        mock_coordinator.data = {"test_sensor": {"title": "Cached"}}
        mock_coordinator_cls.return_value = mock_coordinator

        # Setup
        assert await async_setup_entry(mock_hass, mock_config_entry) is True
        assert DOMAIN in mock_hass.data
        assert "test_entry_id" in mock_hass.data[DOMAIN]

        # Verify cache interaction
        assert mock_hass.data[DOMAIN]["cache_test_entry_id"] == mock_coordinator.data

        # Unload
        assert await async_unload_entry(mock_hass, mock_config_entry) is True
        # Entry ID should be popped, but cache should stay
        assert "test_entry_id" not in mock_hass.data[DOMAIN]
        assert "cache_test_entry_id" in mock_hass.data[DOMAIN]


@pytest.mark.asyncio
async def test_options_update_listener(mock_hass, mock_config_entry):
    """Test that options update triggers a reload."""
    await options_update_listener(mock_hass, mock_config_entry)
    mock_hass.config_entries.async_reload.assert_called_once_with("test_entry_id")


def test_extract_recipe_attributes_invalid_url():
    """Test extracting attributes when URL has no recipe ID."""
    attributes = extract_recipe_attributes("https://www.chefkoch.de/magazin/artikel/")
    assert attributes["status"] == "error"
    assert "Could not extract recipe ID" in attributes["error_message"]


def test_extract_recipe_attributes_api():
    """Test extracting attributes via API using realistic live API JSON format."""
    api_json = {
        "title": "API Spaghetti Carbonara",
        "instructions": "Cook pasta and mix with sauce.",
        "servings": 4,
        "preparationTime": 15,
        "cookingTime": 10,
        "totalTime": 25,
        "difficulty": 1,
        "recipeCuisine": "Italien",
        "previewImageUrlTemplate": "https://img.chefkoch-cdn.de/rezepte/123456/bilder/99999/<format>/carbonara.jpg",
        "nutrition": {
            "kCalories": 582,
            "proteinContent": 27.67,
            "fatContent": 20.45,
            "carbohydrateContent": 71.14,
        },
        "rating": {"rating": 4.9, "numVotes": 150},
        "ingredientGroups": [
            {
                "header": "Hauptzutaten",
                "ingredients": [
                    {
                        "amount": 400,
                        "unit": "g",
                        "name": "Spaghetti",
                        "usageInfo": "oder Tortellini",
                    },
                    {
                        "amount": 150,
                        "unit": "g",
                        "name": "Pancetta",
                        "usageInfo": ", roher",
                    },
                ],
            }
        ],
        "subtitle": "Klassiker aus Italien",
        "savedRecipesCount": 116412,
        "viewCount": 3965603,
        "miscellaneousText": "Super lecker mit etwas Knoblauch!",
        "recipeVideoId": "597",
        "tags": ["Pasta", "Italien", "Schnell"],
        "categoryBreadcrumb": [
            {"id": "61", "title": "Zubereitungsarten"},
            {"id": "164", "title": "Kochen"},
        ],
        "owner": {"displayName": "ChefMaster", "username": "chef_master_99"},
        "siteUrl": "https://www.chefkoch.de/rezepte/123456/carbonara.html",
    }
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = api_json
    mock_response.raise_for_status = MagicMock()

    with patch("requests.get", return_value=mock_response):
        attributes = extract_recipe_attributes(
            "https://www.chefkoch.de/rezepte/123456/carbonara.html"
        )

    assert attributes["title"] == "API Spaghetti Carbonara"
    assert attributes["subtitle"] == "Klassiker aus Italien"
    assert attributes["saved_recipes_count"] == 116412
    assert attributes["view_count"] == 3965603
    assert attributes["author_notes"] == "Super lecker mit etwas Knoblauch!"
    assert attributes["video_id"] == "597"
    assert "Pasta" in attributes["tags"]
    assert "Kochen" in attributes["category_breadcrumb"]
    assert attributes["status"] == "success"
    assert attributes["author"] == "ChefMaster"
    assert attributes["cuisine"] == "Italien"
    assert attributes["difficulty"] == "einfach"
    assert attributes["calories"] == "582 kcal"
    assert attributes["protein"] == "27.67 g"
    assert (
        attributes["image_url"]
        == "https://img.chefkoch-cdn.de/rezepte/123456/bilder/99999/crop-900x600/carbonara.jpg"
    )
    assert "400 g Spaghetti (oder Tortellini)" in attributes["ingredients"]
    assert "150 g Pancetta (roher)" in attributes["ingredients"]
    assert "--- Hauptzutaten ---" in attributes["ingredients"]


def test_fetch_recipe_comments_from_api():
    """Test fetching recipe comments from API."""
    from custom_components.chefkoch_ha import fetch_recipe_comments_from_api

    comments_json = {
        "results": [
            {
                "id": "1",
                "text": "Tolle Soße!",
                "owner": {"displayName": "Anna"},
            },
            {
                "id": "2",
                "text": "Sehr lecker.",
                "owner": {"displayName": "Ben"},
            },
        ]
    }
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = comments_json

    with patch("requests.get", return_value=mock_resp):
        comments = fetch_recipe_comments_from_api("123456", limit=2)

    assert len(comments) == 2
    assert comments[0] == "Anna: Tolle Soße!"
    assert comments[1] == "Ben: Sehr lecker."


def test_fetch_recipe_url_api_filters():
    """Test fetching recipe URL with API search filters (prep_times, ratings, sort)."""
    sensor_config = {
        "type": "search",
        "search_query": "Pasta",
        "prep_times": "30",
        "ratings": "4",
        "sort": "Bewertung",
    }
    api_response = {
        "results": [
            {
                "recipe": {
                    "id": "555555",
                    "title": "Filtered Pasta",
                    "isPlus": False,
                }
            }
        ]
    }
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = api_response

    with patch("requests.get", return_value=mock_resp) as mock_get:
        import asyncio

        from custom_components.chefkoch_ha import _fetch_recipe_url

        url = asyncio.run(_fetch_recipe_url(sensor_config))

    assert url == "https://www.chefkoch.de/rezepte/555555/"
    mock_get.assert_called_once()
    _, kwargs = mock_get.call_args
    params = kwargs.get("params", {})
    assert params.get("query") == "Pasta"
    assert params.get("maxTime") == "30"
    assert params.get("minimumRating") == "4.0"
    assert params.get("sort") == "rating"


def test_extract_recipe_attributes_error():
    """Test extracting attributes when fetch fails."""
    with patch("requests.get", side_effect=Exception("Failed")):
        attributes = extract_recipe_attributes("http://test")
    assert attributes["status"] == "error"


@pytest.mark.asyncio
async def test_fetch_recipe_url_daily():
    """Test fetching daily URL."""
    mock_recipe = MagicMock()
    mock_recipe._url = "https://www.chefkoch.de/rezepte/123456/test.html"
    mock_recipe._id = "123456"
    mock_recipe._gotMeta = False
    mock_searcher = MagicMock()
    mock_searcher.recipeOfTheDay.return_value = mock_recipe

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.text = "application/ld+json"

    with (
        patch("custom_components.chefkoch_ha.Search", return_value=mock_searcher),
        patch("requests.get", return_value=mock_response),
    ):
        url = await _fetch_recipe_url({"type": "daily"})

    assert url == "https://www.chefkoch.de/rezepte/123456/"


@pytest.mark.asyncio
async def test_fetch_recipe_url_random():
    """Test fetching random recipe URL."""
    mock_recipe = MagicMock()
    mock_recipe._url = "https://www.chefkoch.de/rezepte/789/test.html"
    mock_recipe._id = "789"
    mock_recipe._gotMeta = False
    mock_searcher = MagicMock()
    mock_searcher.recipes.return_value = [mock_recipe]

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.text = "application/ld+json"

    with (
        patch("custom_components.chefkoch_ha.Search", return_value=mock_searcher),
        patch("requests.get", return_value=mock_response),
        patch("random.sample", return_value=[mock_recipe]),
    ):
        url = await _fetch_recipe_url({"type": "random"})

    assert url == "https://www.chefkoch.de/rezepte/789/"


@pytest.mark.asyncio
async def test_fetch_recipe_url_plus_skip():
    """Test skipping Plus recipes."""
    recipe_plus = MagicMock()
    recipe_plus._url = "https://www.chefkoch.de/rezepte/1/plus.html"
    # Also set name/id to avoid other mock side effects
    recipe_plus._id = "1"
    recipe_plus._gotMeta = False

    recipe_ok = MagicMock()
    recipe_ok._url = "https://www.chefkoch.de/rezepte/2/ok.html"
    recipe_ok._id = "2"
    recipe_ok._gotMeta = False

    mock_searcher = MagicMock()
    mock_searcher.recipes.return_value = [recipe_plus, recipe_ok]

    def mock_get(url, **kwargs):
        resp = MagicMock()
        resp.status_code = 200
        if "/1/" in url:
            resp.text = "No JSON-LD here"
        else:
            resp.text = "application/ld+json"
        return resp

    with (
        patch("custom_components.chefkoch_ha.Search", return_value=mock_searcher),
        patch("requests.get", side_effect=mock_get),
        patch("random.sample", return_value=[recipe_plus, recipe_ok]),
    ):
        url = await _fetch_recipe_url({"type": "search", "search_query": "test"})

    assert url == "https://www.chefkoch.de/rezepte/2/"


@pytest.mark.asyncio
async def test_async_update_data(mock_hass, mock_config_entry):
    """Test updating data for all sensors."""
    recipe = {"title": "Data", "status": "success", "url": "http://recipe"}
    with patch(
        "custom_components.chefkoch_ha.async_get_recipes",
        new=AsyncMock(return_value=[recipe]),
    ) as mock_get:
        data = await async_update_data(mock_hass, mock_config_entry)
    assert data["test_sensor"] == recipe
    assert mock_get.call_args.kwargs["recipe_type"] == "search"


@pytest.mark.asyncio
async def test_async_update_data_no_result(mock_hass, mock_config_entry):
    """A sensor without any matching recipe gets a warning placeholder."""
    with patch(
        "custom_components.chefkoch_ha.async_get_recipes",
        new=AsyncMock(return_value=[]),
    ):
        data = await async_update_data(mock_hass, mock_config_entry)
    assert data["test_sensor"]["status"] == "warning"
