import easyocr
import numpy as np
import cv2

# Initialize EasyOCR reader
reader = easyocr.Reader(['en'])


def preprocess_image(image):
    # Convert BGR image to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Reduce image noise
    denoised = cv2.GaussianBlur(gray, (3, 3), 0)

    return denoised


def extract_text(image_bytes: bytes) -> list[str]:

    # Convert image bytes into a NumPy array
    nparr = np.frombuffer(image_bytes, np.uint8)

    # Decode image
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Invalid or unsupported image file")

    # Preprocess image
    preprocessed_image = preprocess_image(image)

    # Extract text using EasyOCR
    result = reader.readtext(
        preprocessed_image,
        detail=0
    )

    return result