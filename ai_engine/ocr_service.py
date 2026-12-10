import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
from pathlib import Path

# Configure Tesseract for Windows.
# Change this path only if your installation is elsewhere.
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if Path(TESSERACT_PATH).exists():
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
def extract_text(image_path):
    try:
        # Open document image
        image = Image.open(image_path)
        # Convert image to grayscale
        image = image.convert("L")
        # Improve contrast
        image = ImageEnhance.Contrast(image).enhance(2)
        # Remove minor noise
        image = image.filter(ImageFilter.SHARPEN)
        # Extract text
        extracted_text = pytesseract.image_to_string(
            image,
            lang="eng",
            config="--oem 3 --psm 6"
        )
        return extracted_text.strip()
    except Exception as error:
        return f"OCR_ERROR: {str(error)}"
if __name__ == "__main__":
    print("OCR Service Ready!")
