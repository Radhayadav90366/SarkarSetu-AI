from pathlib import Path
from .document_agent import process_document

BASE_DIR = Path(__file__).resolve().parent.parent

documents = {
    "identity": "identity.png",
    "land_record": "land_record.png",
    "bank_passbook": "bank_passbook.png",
    "farmer_registration": "farmer_registration.png"
}

for document_name, filename in documents.items():

    image_path = BASE_DIR / "sample_documents" / filename

    result = process_document(document_name, image_path)

    print("\nDOCUMENT:", document_name)
    print("STATUS:", result["status"])
    print("EXTRACTED FIELDS:")

    for key, value in result["fields"].items():
        print(f"{key}: {value}")