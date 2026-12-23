import json
import re
from pathlib import Path
from rapidfuzz import process, fuzz


# Load database using an absolute project path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "processed" / "ingredients_db.json"

with open(DB_PATH, "r", encoding="utf-8") as f:
    INGREDIENT_DB = json.load(f)


E_PATTERN = re.compile(r"^(?:e|ins)[\s\-]?(\d{3,4}[a-z]?)$")


def normalize(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"\s+", " ", text)
    return text


def match_ingredient(ingredient: str, threshold: int = 90):

    ingredient = normalize(ingredient)

    if not ingredient:
        return ingredient, "unknown"

    # Handle E-codes and INS codes
    code = E_PATTERN.match(ingredient)

    if code:
        key = "e" + code.group(1)

        if key in INGREDIENT_DB:
            return key, INGREDIENT_DB[key]

        return ingredient, "unknown"

    # Exact database match
    if ingredient in INGREDIENT_DB:
        return ingredient, INGREDIENT_DB[ingredient]

    # Fuzzy matching
    if not INGREDIENT_DB:
        return ingredient, "unknown"

    result = process.extractOne(
        ingredient,
        INGREDIENT_DB.keys(),
        scorer=fuzz.ratio
    )

    if result is not None:
        match, score, _ = result

        if score >= threshold:
            return match, INGREDIENT_DB[match]

    return ingredient, "unknown"


def classify_ingredients(ingredients: list[str]) -> list[dict]:

    results = []

    for ing in ingredients:
        matched_name, category = match_ingredient(ing)

        results.append({
            "ingredient": ing,
            "matched_as": matched_name,
            "category": category
        })

    return results