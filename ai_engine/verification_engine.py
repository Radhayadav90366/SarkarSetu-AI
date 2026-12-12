
from pathlib import Path
try:
    from .document_agent import process_document
except ImportError:
    from document_agent import process_document
from difflib import SequenceMatcher
import re


BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENT_FOLDER = BASE_DIR / "sample_documents"


REQUIRED_DOCUMENTS = {
    "identity": "identity.png",
    "land_record": "land_record.png",
    "bank_passbook": "bank_passbook.png",
    "farmer_registration": "farmer_registration.png"
}


def clean_value(value):
    """Convert text to a comparable format."""
    return re.sub(r"[^a-z0-9]", "", value.lower())


def get_field(fields, possible_names):
    """Find a field even if OCR labels vary."""
    for name in possible_names:
        value = fields.get(name)
        if value:
            return value.strip()
    return ""


def compare_names(reference, submitted):
    """Compare two names without automatically rejecting abbreviations."""
    first = clean_value(reference)
    second = clean_value(submitted)

    if not first or not second:
        return "NOT_AVAILABLE"

    if first == second:
        return "MATCH"

    # Example: Ravi Kumar and Ravi K
    if first.startswith(second) or second.startswith(first):
        return "REVIEW"

    similarity = SequenceMatcher(None, first, second).ratio()

    if similarity >= 0.80:
        return "REVIEW"

    return "MISMATCH"


def verify_documents(document_paths=None):

    if document_paths is None:
        document_paths = {
            name: DOCUMENT_FOLDER / filename
            for name, filename in REQUIRED_DOCUMENTS.items()
        }

    results = {}
    missing_documents = []

    # Step 1: Process all required documents
    for document_name in REQUIRED_DOCUMENTS:

        image_path = document_paths.get(document_name)

        if not image_path:
            missing_documents.append(document_name)
            continue

        image_path = Path(image_path)

        if not image_path.exists():
            missing_documents.append(document_name)
            continue

        result = process_document(document_name, image_path)
        results[document_name] = result
    issues = []
    checks = []

    # Step 2: Check document completeness
    for document_name in REQUIRED_DOCUMENTS:

        if document_name in missing_documents:
            issues.append({
                "type": "MISSING_DOCUMENT",
                "document": document_name,
                "message": f"{document_name} document is missing."
            })

        elif results[document_name]["status"] != "SUCCESS":
            issues.append({
                "type": "DOCUMENT_PROCESSING_ERROR",
                "document": document_name,
                "message": f"{document_name} needs manual inspection."
                })

    # Step 3: Extract fields from individual documents
    identity = results.get("identity", {}).get("fields", {})
    land = results.get("land_record", {}).get("fields", {})
    bank = results.get("bank_passbook", {}).get("fields", {})
    registration = results.get(
        "farmer_registration", {}
    ).get("fields", {})

    # Step 4: Get farmer names
    identity_name = get_field(
        identity, ["farmer_name", "name"]
    )

    land_name = get_field(
        land, ["owner_name", "farmer_name"]
    )

    bank_name = get_field(
        bank, ["account_holder", "account_holder_name"]
    )

    registration_name = get_field(
        registration, ["farmer_name", "name"]
    )

    # Step 5: Compare names across documents
    name_documents = {
        "land_record": land_name,
        "bank_passbook": bank_name,
        "farmer_registration": registration_name
    }

    for document_name, submitted_name in name_documents.items():

        if not identity_name or not submitted_name:
            checks.append({
                "check": f"name_comparison_{document_name}",
                "result": "NOT_AVAILABLE"
            })
            continue

        comparison = compare_names(
            identity_name, submitted_name
        )

        checks.append({
            "check": f"name_comparison_{document_name}",
            "result": comparison
        })

        if comparison == "REVIEW":
            issues.append({
                "type": "NAME_REVIEW",
                "document": document_name,
                "message": (
                    f"Name in identity document is "
                    f"'{identity_name}', while the name in "
                    f"{document_name} is '{submitted_name}'. "
                    "Please review the abbreviation or spelling."
                )
            })

        elif comparison == "MISMATCH":
            issues.append({
                "type": "NAME_MISMATCH",
                "document": document_name,
                "message": (
                    f"Name mismatch: identity document has "
                    f"'{identity_name}', but {document_name} "
                    f"has '{submitted_name}'."
                )
            })

    # Step 6: Compare village details
    identity_village = get_field(identity, ["village"])
    land_village = get_field(land, ["village"])
    registration_village = get_field(
        registration, ["village"]
    )

    for document_name, submitted_village in [
        ("land_record", land_village),
        ("farmer_registration", registration_village)
    ]:

        if not identity_village or not submitted_village:
            continue

        if clean_value(identity_village) != clean_value(
            submitted_village
        ):
            issues.append({
                "type": "VILLAGE_MISMATCH",
                "document": document_name,
                "message": (
                    f"Village differs between identity "
                    f"and {document_name}."
                )
            })
        else:
            checks.append({
                "check": f"village_comparison_{document_name}",
                "result": "MATCH"
            })

    # Step 7: Compare land area
    land_area = get_field(land, ["land_area"])
    registration_area = get_field(
        registration, ["land_area"]
    )

    if land_area and registration_area:
        if clean_value(land_area) != clean_value(
            registration_area
        ):
            issues.append({
                "type": "LAND_AREA_MISMATCH",
                "document": "farmer_registration",
                "message": (
                    f"Land area differs: land record says "
                    f"'{land_area}', registration says "
                    f"'{registration_area}'."
                )
            })
        else:
            checks.append({
                "check": "land_area_comparison",
                "result": "MATCH"
            })

    # Step 8: Determine overall status
    if missing_documents:
        overall_status = "INCOMPLETE"

    elif any(
        item["type"] in [
            "NAME_MISMATCH",
            "VILLAGE_MISMATCH",
            "LAND_AREA_MISMATCH",
            "DOCUMENT_PROCESSING_ERROR"
        ]
        for item in issues
    ):
        overall_status = "REVIEW_REQUIRED"

    elif issues:
        overall_status = "REVIEW_REQUIRED"

    else:
        overall_status = "CONSISTENCY_CHECK_PASSED"

    # Step 9: Generate final report
    report = {
        "project": "SarkarSetu AI",
        "overall_status": overall_status,
        "documents_processed": len(results),
        "missing_documents": missing_documents,
        "checks": checks,
        "issues": issues,
        "human_review_required": overall_status !=
            "CONSISTENCY_CHECK_PASSED"
    }

    return report


if __name__ == "__main__":

    report = verify_documents()

    print("\n========== SARKARSETU AI REPORT ==========")

    print("Overall Status:", report["overall_status"])

    print(
        "Documents Processed:",
        report["documents_processed"]
    )

    print("Missing Documents:", report["missing_documents"])

    print("\nCHECK RESULTS:")

    for check in report["checks"]:
        print(check)

    print("\nISSUES FOUND:")

    for issue in report["issues"]:
        print(issue)

    print(
        "\nHuman Review Required:",
        report["human_review_required"]
    )

    print("\n==========================================")