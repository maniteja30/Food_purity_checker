import re

STOP_WORDS = [
    "nutrition",
    "allergen",
    "contains",
    "manufactured",
    "marketed",
    "best before",
    "storage",
    "net weight"
]


def isolate_ingredient_section(text: str) -> str:
    lowered = text.lower()

    # Find the beginning of the ingredients section
    match = re.search(r"ingred[a-z]*\s*:?\s*", lowered)

    if match is None:
        return ""

    section = lowered[match.end():]

    # Stop at unrelated label sections
    cut = len(section)

    for word in STOP_WORDS:
        idx = section.find(word)

        if idx != -1:
            cut = min(cut, idx)

    return section[:cut]


def extract_ingredients(text: str) -> list[str]:
    cleaned = text.lower()

    # Remove the ingredients heading
    cleaned = re.sub(r"ingred[a-z]*\s*:?", "", cleaned)

    # Remove percentages
    cleaned = re.sub(r"\d+(?:\.\d+)?\s*%", "", cleaned)

    # Convert parentheses and separators into commas
    cleaned = re.sub(r"[()\[\];]", ",", cleaned)

    # Keep letters, numbers, commas, spaces and hyphens
    cleaned = re.sub(r"[^a-z0-9,\s\-]", "", cleaned)

    # Split into individual entries
    parts = cleaned.split(",")

    # Normalize whitespace
    parts = [re.sub(r"\s+", " ", p).strip() for p in parts]

    return [p for p in parts if p]