from pathlib import Path
from .ocr_service import extract_text

# Find the sample documents folder
BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENT_FOLDER = BASE_DIR / "sample_documents"

documents = [
    "identity.png",
    "land_record.png",
    "bank_passbook.png",
    "farmer_registration.png"
]

for document in documents:

    print("\n" + "=" * 50)
    print("DOCUMENT:", document)
    print("=" * 50)

    document_path = DOCUMENT_FOLDER / document

    result = extract_text(document_path)

    print(result)

    print("\nOCR completed!")