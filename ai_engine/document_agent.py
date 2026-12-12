
from pathlib import Path
member-2
try:
    from .ocr_service import extract_text
except ImportError:
    from ocr_service import extract_text
from .ocr_service import extract_text
main


def extract_fields(text):

    fields = {}

    for line in text.splitlines():

        if ":" in line:

            key, value = line.split(":", 1)

            key = key.strip().lower().replace(" ", "_")
            value = value.strip()

            if value:
                fields[key] = value

    return fields


def process_document(document_name, image_path):

    # Read the document
    extracted_text = extract_text(image_path)

    if extracted_text.startswith("OCR_ERROR:"):
        return {
            "document_name": document_name,
            "status": "ERROR",
            "fields": {},
            "raw_text": extracted_text
        }

    # Extract structured information
    extracted_fields = extract_fields(extracted_text)
    if not extracted_fields:
        return{
            "document_name": document_name,
            "status": "NEEDS_REVIEW",
            "fields": {},
            "raw_text": extracted_text
        }
    return {
        "document_name": document_name,
        "status": "SUCCESS",
        "fields": extracted_fields,
        "raw_text": extracted_text
    }


if __name__ == "__main__":

    base_dir = Path(__file__).resolve().parent.parent

    sample = base_dir / "sample_documents" / "identity.png"

    result = process_document("identity", sample)

    print("\nDOCUMENT AGENT RESULT")
    print(result)