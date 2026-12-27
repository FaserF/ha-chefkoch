"""Filter constants and heuristics for Chefkoch recipe filtering."""

from __future__ import annotations

MEAL_TYPES = [
    "any",
    "main",
    "dessert",
    "breakfast",
    "soup",
    "salad",
    "snack",
    "side",
    "drink",
]
DIETS = [
    "vegan",
    "vegetarian",
    "low_carb",
    "low_calorie",
    "low_fat",
    "gluten_free",
]
DIFFICULTIES = ["einfach", "normal", "pfiffig"]
_DIFFICULTY_RANK = {"einfach": 1, "normal": 2, "pfiffig": 3}
SORT_MODES = ["relevance", "rating", "newest"]

# --- Legacy (v3.1) option values from the old search-sensor form ---------------
_LEGACY_MEAL_TYPES = {
    "hauptspeise": "main",
    "vorspeise": "snack",
    "beilage": "side",
    "dessert": "dessert",
    "snack": "snack",
    "frühstück": "breakfast",
}
_LEGACY_DIETS = {
    "vegetarisch": "vegetarian",
    "vegan": "vegan",
    "kalorienarm": "low_calorie",
    "low carb": "low_carb",
    "fettarm": "low_fat",
}
_LEGACY_RATINGS = {"2": 2.0, "3": 3.0, "4": 4.0, "5": 4.5, "top": 4.5}
_LEGACY_SORT = {"bewertung": "rating", "neuheiten": "newest", "empfehlung": "relevance"}

# --- Meal-type heuristics -------------------------------------------------------
# Title words that clearly describe sweet dishes / drinks / baked goods.
_DESSERT_SUFFIXES = (
    "kuchen",
    "torte",
    "törtchen",
    "dessert",
    "nachtisch",
    "nachspeise",
    "kekse",
    "keks",
    "plätzchen",
    "muffin",
    "muffins",
    "brownie",
    "brownies",
    "cupcake",
    "cupcakes",
    "pudding",
    "mousse",
    "tiramisu",
    "cheesecake",
    "crumble",
    "marmelade",
    "konfitüre",
    "kompott",
    "eiscreme",
    "smoothie",
    "cocktail",
    "bowle",
    "punsch",
    "glühwein",
    "likör",
    "gebäck",
    "lebkuchen",
    "stollen",
    "parfait",
    "cookies",
    "cookie",
    "pie",
    "crossies",
    "konfekt",
    "praline",
    "pralinen",
    "fudge",
    "riegel",
)
_DESSERT_EXACT = {
    "eis",
    "creme",
    "brûlée",
    "brulee",
    "süßspeise",
    "süß",
    "süss",
    "sorbet",
}
# "...kuchen" dishes that are savoury and fine for dinner.
_SAVORY_EXCEPTIONS = (
    "pfannkuchen",
    "reibekuchen",
    "kartoffelkuchen",
    "zwiebelkuchen",
    "flammkuchen",
    "speckkuchen",
    "fleischkuchen",
    "hackfleischkuchen",
    "gemüsekuchen",
    "spinatkuchen",
    "lauchkuchen",
    "kürbispie",
    "shepherd",
    "cottage",
    "pot pie",
    "pork pie",
    "steak and",
)
# Breadcrumb/category fragments that are *not* a main dish.
_NON_MAIN_CRUMBS = (
    "dessert",
    "nachspeise",
    "nachtisch",
    "kuchen",
    "torten",
    "torte",
    "eis",
    "süßspeise",
    "cremes",
    "backen & süßspeisen",
    "kekse",
    "plätzchen",
    "getränke",
    "cocktail",
    "shake",
    "bowle",
    "punsch",
    "frühstück",
    "breakfast",
    "aufstrich",
    "saucen & dips",
    "grundrezepte",
    "brot und brötchen",
    "confiserie",
    "gewürzmischung",
)
# Tags that mark sweets / baking (matched on word level against tags + categories).
_NON_MAIN_TAGS = (
    "konfiserie",
    "konfekt",
    "naschen",
    "süßigkeit",
    "süßigkeiten",
    "dessert",
    "nachtisch",
    "nachspeise",
    "gebäck",
    "plätzchen",
    "kuchen",
    "torte",
    "kekse",
)
_MAIN_CRUMBS = ("hauptspeise", "hauptgericht", "main course", "eintopf", "suppen")

# meal -> (breadcrumb fragments, title suffixes/words)
_MEAL_POSITIVE: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "dessert": (
        (
            "dessert",
            "nachspeise",
            "kuchen",
            "torte",
            "eis",
            "süßspeise",
            "cremes",
            "kekse",
            "plätzchen",
            "backen & süßspeisen",
        ),
        _DESSERT_SUFFIXES,
    ),
    "breakfast": (
        ("frühstück", "breakfast", "brunch"),
        ("müsli", "porridge", "granola", "frühstück", "brunch", "rührei", "pancakes"),
    ),
    "soup": (
        ("suppe", "eintopf", "soup"),
        ("suppe", "eintopf", "brühe", "soup", "stew"),
    ),
    "salad": (("salat", "salad"), ("salat", "salad", "bowl")),
    "snack": (
        ("snack", "fingerfood", "party", "vorspeise", "starter"),
        ("snack", "dip", "fingerfood", "häppchen", "wrap"),
    ),
    "side": (("beilage", "side"), ("beilage", "kroketten", "püree", "reis")),
    "drink": (
        ("getränke", "cocktail", "shake", "bowle", "punsch", "drink"),
        ("shake", "smoothie", "cocktail", "bowle", "punsch", "limonade", "glühwein"),
    ),
}
