from fastapi import FastAPI, UploadFile, File, HTTPException

from src.ocr import extract_text
from src.ner import extract_ingredients, isolate_ingredient_section
from src.matching import classify_ingredients
from src.scoring import compute_purity_score

app = FastAPI(title="Food Purity Checker API")

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}


@app.get("/")
def read_root():
    return {"status": "Food Purity Checker API is running"}


@app.post("/scan")
async def scan_label(file: UploadFile = File(...)):

    try:
        # Validate file extension
        filename = file.filename or ""
        extension = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""

        if f".{extension}" not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Only JPG, JPEG and PNG images are supported"
            )

        contents = await file.read()

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )

        # OCR
        try:
            extracted_text = extract_text(contents)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception:
            raise HTTPException(
                status_code=500,
                detail="Failed to process image using OCR"
            )

        if not extracted_text:
            raise HTTPException(
                status_code=422,
                detail="Could not extract readable text from image"
            )

        full_text = " ".join(extracted_text)

        # Ingredient extraction
        section = isolate_ingredient_section(full_text)

        if not section.strip():
            raise HTTPException(
                status_code=422,
                detail="Could not find an ingredients section"
            )

        ingredients = extract_ingredients(section)

        if not ingredients:
            raise HTTPException(
                status_code=422,
                detail="Could not identify individual ingredients"
            )

        # Matching and classification
        classified = classify_ingredients(ingredients)

        # Scoring
        purity = compute_purity_score(classified)

        return {
            "filename": filename,
            "extracted_text": extracted_text,
            "ingredients": classified,
            "purity": purity
        }

    finally:
        await file.close()