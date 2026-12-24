<!-- readme:header-start -->
<!-- ha-marketplace:exclude-start -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=03a9f4&height=200&section=header&text=Chefkoch&fontSize=44&fontColor=ffffff&fontAlignY=40&desc=Homeassistant%20Integration%20for%20Chefkoch.de%20reciepes%20fetching&descAlignY=68&descSize=18" alt="Chefkoch Banner" width="100%">
</p>
<!-- ha-marketplace:exclude-end -->

# Chefkoch

<!-- ha-marketplace:exclude-start -->
[![CI](https://github.com/FaserF/ha-chefkoch/actions/workflows/ci.yml/badge.svg)](https://github.com/FaserF/ha-chefkoch/actions/workflows/ci.yml)
[![Downloads (Current release)](https://img.shields.io/github/downloads/FaserF/ha-chefkoch/latest/chefkoch_ha.zip?label=Downloads%20(Current%20release)&style=flat-square)](https://github.com/FaserF/ha-chefkoch/releases)
[![GitHub Release](https://img.shields.io/github/v/release/FaserF/ha-chefkoch?style=flat-square)](https://github.com/FaserF/ha-chefkoch/releases)
[![License](https://img.shields.io/github/license/FaserF/ha-chefkoch.svg?style=flat-square)](LICENSE)
[![Home Assistant Marketplace (fka HACS)](https://img.shields.io/badge/HA-Marketplace-blue.svg?style=flat-square)](https://my.home-assistant.io/redirect/marketplace_repository/?repository=FaserF/ha-chefkoch&category=integration)
[![Add to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=chefkoch_ha)
[![Documentation](https://img.shields.io/badge/docs-Astro_Starlight-blue.svg?style=flat-square)](https://faserf.github.io/ha-chefkoch/)
<!-- ha-marketplace:exclude-end -->

Homeassistant Integration for Chefkoch.de reciepes fetching

## 🧭 Quick Links

| | | | |
| :--- | :--- | :--- | :--- |
| [📖 Docs](https://faserf.github.io/ha-chefkoch/) | [✨ Features](#-features) | [📦 Installation](#-installation) | [🐛 Issues](https://github.com/FaserF/ha-chefkoch/issues) |
| [🏠 All HA Projects](https://fabiseitz.de/ha) | [🤝 Contributing](#-contributing) | [❤️ Support](#-support-this-project) | [📄 License](#-license) |
<!-- readme:header-end -->

<!-- readme:docs-start -->
## 📖 Website, Live Demo & Documentation

> Explore the website & interactive documentation at **[https://faserf.github.io/ha-chefkoch/](https://faserf.github.io/ha-chefkoch/)** — featuring full-text search, dark/light mode, configuration guides, and FAQ.

[🛡️ Security](https://faserf.github.io/ha-chefkoch/security/)
<!-- readme:docs-end -->

<!-- readme:auto-start -->

## 🏗️ Architecture Overview

Homeassistant Integration for Chefkoch.de reciepes fetching (`v3.1.1-dev0`)

- **Type:** `ha-integration`
- **Repository:** `https://github.com/FaserF/ha-chefkoch`
- **HA Domain:** `chefkoch_ha` (`cloud_polling`)
- **Detected CLI Flags:** 3 option(s)

## 📋 Prerequisites

- Home Assistant `2025.1.0+`
- HACS / Home Assistant Marketplace (recommended) or manual copy

## 🚀 Quickstart

1. Install via **Home Assistant Marketplace (fka HACS)** or copy `custom_components/chefkoch_ha` into your HA `/config/custom_components/`.
2. Restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration** and select **Chefkoch**.

## ⚙️ Configuration

| Key | Scope | Type | Description |
| :--- | :--- | :--- | :--- |
| `update_interval` | `config:user, options:update_interval` | `string/auto` | Update interval (hours) |
| `meal_type` | `config:user, options:filters, options:add_sensor_form, options:edit_sensor_form` | `string/auto` | Default meal type (use 'main' for dinner planning) |
| `default_sensors` | `config:user, options:default_sensors` | `string/auto` | Sensors to create |
| `privacy_accepted` | `config:privacy` | `string/auto` | I understand and accept this data processing |
| `sentinel_issues_opt_in` | `config:privacy` | `string/auto` | Optional: Share redacted error & diagnostic reports via HA Sentinel |
| `sentinel_analytics_opt_in` | `config:privacy` | `string/auto` | Optional: Share anonymous usage counters via HA Sentinel |
| `diets` | `options:filters, options:sensor_filters` | `option` | Diets |
| `max_total_minutes` | `options:filters, options:sensor_filters` | `option` | Max. total time (minutes) |
| `min_rating` | `options:filters, options:sensor_filters` | `option` | Min. rating (1-5) |
| `max_difficulty` | `options:filters, options:sensor_filters` | `option` | Max. difficulty |
| `sort` | `options:filters, options:sensor_filters` | `option` | Sort order |
| `include_keywords` | `options:filters_advanced, options:sensor_filters` | `option` | Must contain one of |
| `exclude_keywords` | `options:filters_advanced, options:sensor_filters` | `option` | Must not contain (title, tags, category) |
| `exclude_ingredients` | `options:filters_advanced, options:sensor_filters` | `option` | Excluded ingredients |
| `categories` | `options:filters_advanced, options:sensor_filters` | `option` | Only these categories / cuisines |
| `exclude_categories` | `options:filters_advanced, options:sensor_filters` | `option` | Excluded categories |
| `max_calories` | `options:filters_advanced, options:sensor_filters` | `option` | Max. calories per serving |
| `primary_provider` | `options:providers` | `option` | Primary source |
| `fallback_providers` | `options:providers` | `option` | Fallback sources |
| `spoonacular_api_key` | `options:providers` | `option` | Spoonacular API key |
| `search_query` | `options:add_sensor, options:add_sensor_form, options:edit_sensor_form` | `option` | Keyword (e.g., 'Pasta') |
| `suggestion` | `options:add_sensor_suggestions` | `option` | Suggestions |
| `name` | `options:add_sensor_form, options:edit_sensor_form` | `option` | Sensor name (e.g., 'Quick dinner') |
| `type` | `options:add_sensor_form` | `option` | Sensor type |
| `provider` | `options:add_sensor_form, options:edit_sensor_form` | `option` | Recipe source |
| `configure_filters` | `options:add_sensor_form, options:edit_sensor_form` | `option` | Configure detailed filters |
| `sensor_id` | `options:edit_sensor` | `option` | Sensor |
| `sensors_to_remove` | `options:remove_sensor` | `option` | Select sensors to remove |
| `weather_seasonal_mode` | `options:configure_weather` | `option` | Seasonal Theme Mode |
| `include_holiday_specials` | `options:configure_weather` | `option` | Include holiday specials (Halloween, Christmas, Easter) |
| `weather_entity` | `options:configure_weather` | `option` | Weather Entity (optional) |

## 🔌 Services & Endpoints

**Home Assistant Services:** `chefkoch_ha.add_to_shopping_list`, `chefkoch_ha.format_recipes`, `chefkoch_ha.generate_meal_plan`, `chefkoch_ha.get_recipe`, `chefkoch_ha.get_recipe_details`, `chefkoch_ha.get_recommendations`, `chefkoch_ha.refresh_recipe`, `chefkoch_ha.search_recipes`

## 🔗 Automatic FaserF Ecosystem Connectors

| Connector | Protocol | Integration |
| :--- | :--- | :--- |
| **Home Assistant Supervisor / Core** | `native` | Standardized `faserf-ha-templates` / `faserf-addon-sdk` lifecycle & repairs |

## 🛠️ Troubleshooting

- `cannot_connect`: Failed to connect. Please check host, network, or service availability.
- `invalid_auth`: Invalid authentication credentials.
- `invalid_url`: Invalid URL format.
- `no_results`: No matching results found. Please adjust your search.
- `privacy_required`: Please confirm the data processing notice to continue.
- `timeout`: Connection timed out. Please try again.
- `unknown`: Unexpected error occurred.

<!-- readme:auto-end -->

<!-- readme:install-start -->
<!-- ha-marketplace:exclude-start -->
## 📦 Installation

### Home Assistant Marketplace (fka HACS) (Recommended)

1. Open **Home Assistant Marketplace** (or **HACS**) in Home Assistant.
2. Search for **ha-chefkoch** (or add `https://github.com/FaserF/ha-chefkoch` as a custom repository).
3. Download the integration and restart Home Assistant.
4. Add the integration via **Settings → Devices & Services → Add Integration** (`chefkoch_ha`).

> 💡 **Browse all FaserF Home Assistant integrations & add-ons:** [https://fabiseitz.de/ha](https://fabiseitz.de/ha)

<!-- ha-marketplace:exclude-end -->
<!-- readme:install-end -->

<!-- readme:support-start -->
## ❤️ Support This Project

> I maintain this project in my **free time** — bug hunting, new features, and testing on real hardware. Every donation helps keep open-source projects independent and 100% free.

<div align="center">

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor%20on-GitHub-%23EA4AAA?style=for-the-badge&logo=github-sponsors&logoColor=white)](https://github.com/sponsors/FaserF)&nbsp;&nbsp;
[![PayPal](https://img.shields.io/badge/Donate%20via-PayPal-%2300457C?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/FaserF)

</div>

More sponsorship options: [https://github.com/sponsors/FaserF](https://github.com/sponsors/FaserF)
<!-- readme:support-end -->

<!-- readme:footer-start -->
## 🤖 Autonomous Agent Commands

Interact with `faserf-hermes-agent[bot]` in issues and pull requests:

- `@faserf-hermes-agent review` — Request an on-demand automated code review.
- `@faserf-hermes-agent resolve` — Request autonomous investigation and bugfix PR generation.
- `@faserf-hermes-agent help` — Display supported commands and capabilities.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome via the [issues page](https://github.com/FaserF/ha-chefkoch/issues).

## 📄 License

Distributed under the [MIT License](LICENSE).
<!-- readme:footer-end -->
