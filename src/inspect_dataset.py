
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "ingredients_dataset.csv"
)


def inspect_dataset():

    print("Loading dataset...")

    df = pd.read_csv(DATASET_PATH)

    # 1. Basic information
    print("\n========== DATASET OVERVIEW ==========")
    print("Shape:", df.shape)
    print("Columns:", df.columns.tolist())

    # 2. Missing values
    print("\n========== MISSING VALUES ==========")
    print(df.isnull().sum())

    # 3. Duplicate products
    print("\n========== DUPLICATES ==========")
    print("Duplicate product codes:", df["code"].duplicated().sum())

    # 4. Ingredient text statistics
    df["ingredient_count"] = (
        df["ingredients_text"]
        .str.split(",")
        .str.len()
    )

    df["ingredient_text_length"] = (
        df["ingredients_text"].str.len()
    )

    print("\n========== INGREDIENT STATISTICS ==========")
    print(df[[
        "ingredient_count",
        "ingredient_text_length"
    ]].describe())

    # 5. Sample products
    print("\n========== SAMPLE PRODUCTS ==========")

    for _, row in df.head(5).iterrows():
        print("\nProduct:", row["product_name"])
        print("Ingredients:", row["ingredients_text"][:500])

    # 6. Longest ingredient lists
    print("\n========== PRODUCTS WITH LONG INGREDIENT LISTS ==========")

    longest = df.nlargest(5, "ingredient_count")

    for _, row in longest.iterrows():
        print(
            row["product_name"],
            "| Ingredient count:",
            row["ingredient_count"]
        )


if __name__ == "__main__":
    inspect_dataset()
