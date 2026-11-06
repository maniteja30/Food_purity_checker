
import pandas as pd
from pathlib import Path

# Resolve paths relative to this script, not the terminal's directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "en.openfoodfacts.org.products.tsv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "ingredients_dataset.csv"
)

CHUNK_SIZE = 50000
MAX_PRODUCTS = 50000
RANDOM_SEED = 42

REQUIRED_COLUMNS = [
    "code",
    "product_name",
    "ingredients_text"
]


def prepare_dataset():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {INPUT_FILE}")

    print("Reading Open Food Facts dataset...")

    reservoir = pd.DataFrame(columns=REQUIRED_COLUMNS)

    total_rows = 0
    valid_rows = 0

    reader = pd.read_csv(
        INPUT_FILE,
        sep="\t",
        usecols=REQUIRED_COLUMNS,
        dtype=str,
        chunksize=CHUNK_SIZE,
        encoding="utf-8",
        on_bad_lines="skip",
        keep_default_na=False
    )

    for chunk in reader:

        total_rows += len(chunk)

        # Remove records without usable ingredient information.
        chunk["ingredients_text"] = (
            chunk["ingredients_text"].str.strip()
        )

        chunk["product_name"] = (
            chunk["product_name"].str.strip()
        )

        chunk = chunk[
            (chunk["ingredients_text"] != "")
            & (chunk["product_name"] != "")
        ].copy()

        # Remove duplicate product codes within this chunk.
        chunk = chunk.drop_duplicates(subset=["code"])

        valid_rows += len(chunk)

        # Keep a reproducible, approximately uniform sample
        # across the entire dataset rather than just its first rows.
        combined = pd.concat(
            [reservoir, chunk],
            ignore_index=True
        )

        reservoir = combined.sample(
            n=min(MAX_PRODUCTS, len(combined)),
            random_state=RANDOM_SEED
        )

        print(f"Processed {total_rows:,} rows...")

    # Remove duplicates in the final sample.
    reservoir = reservoir.drop_duplicates(subset=["code"])

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    reservoir.to_csv(OUTPUT_FILE, index=False)

    print("\nDataset preparation complete!")
    print(f"Rows scanned: {total_rows:,}")
    print(f"Rows with usable ingredients: {valid_rows:,}")
    print(f"Products in output: {len(reservoir):,}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    prepare_dataset()

