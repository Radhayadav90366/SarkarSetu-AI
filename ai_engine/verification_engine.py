from pathlib import Path
member-2
try:
    from .document_agent import process_document
except ImportError:
    from document_agent import process_document

from typing import Any, Mapping
main
from difflib import SequenceMatcher
import re

from .document_agent import process_document


BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENT_FOLDER = BASE_DIR / "sample_documents"

REQUIRED_DOCUMENTS = {
    "identity": "identity.png",
    "land_record": "land_record.png",
    "bank_passbook": "bank_passbook.png",
    "farmer_registration": "farmer_registration.png"
}


def clean_value(value: Any) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def get_field(
    fields: Mapping[str, Any],
    possible_names: list[str]
) -> str:

    for name in possible_names:
        value = fields.get(name)

        if value is not None and str(value).strip():
            return str(value).strip()

    return ""


def compare_names(reference: str, submitted: str) -> str:

    first = clean_value(reference)
    second = clean_value(submitted)

    if not first or not second:
        return "NOT_AVAILABLE"

    if first == second:
        return "MATCH"

    if first.startswith(second) or second.startswith(first):
        return "REVIEW"

    similarity = SequenceMatcher(
        None, first, second
    ).ratio()

    if similarity >= 0.80:
        return "REVIEW"

    return "MISMATCH"


def verify_documents(
    document_paths: Mapping[str, str | Path] | None = None
) -> dict[str, Any]:

    results = {}
    missing_documents = []

    # STEP 1: Process documents

    for document_name, filename in REQUIRED_DOCUMENTS.items():

        if document_paths is None:
            image_path = DOCUMENT_FOLDER / filename

        else:
            uploaded_path = document_paths.get(document_name)

            if not uploaded_path:
                missing_documents.append(document_name)
                continue

            image_path = Path(uploaded_path)

        if not image_path.is_file():
            missing_documents.append(document_name)
            continue

        result = process_document(
            document_name,
            image_path
        )

        results[document_name] = result

    issues = []
    checks = []

    # STEP 2: Check completeness

    for document_name in REQUIRED_DOCUMENTS:

        if document_name in missing_documents:

            issues.append({
                "type": "MISSING_DOCUMENT",
                "document": document_name,
                "message": f"{document_name} document is missing."
            })

member-2
        elif results[document_name]["status"] != "SUCCESS":      
        elif results[document_name]["status"] != "PROCESSED":
main
            issues.append({
                "type": "DOCUMENT_PROCESSING_ERROR",
                "document": document_name,
                "message": f"{document_name} needs manual inspection."
                })

    # STEP 3: Extract fields

    identity = results.get("identity", {}).get("fields", {})
    land = results.get("land_record", {}).get("fields", {})
    bank = results.get("bank_passbook", {}).get("fields", {})

    registration = results.get(
        "farmer_registration", {}
    ).get("fields", {})

    # STEP 4: Extract names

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

    # STEP 5: Compare names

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
            identity_name,
            submitted_name
        )

        checks.append({
            "check": f"name_comparison_{document_name}",
            "result": comparison
        })

        if comparison in ["REVIEW", "MISMATCH"]:

            issues.append({
                "type": f"NAME_{comparison}",
                "document": document_name,
                "message": (
                    f"Identity document name is '{identity_name}', "
                    f"but {document_name} contains "
                    f"'{submitted_name}'. Please review."
                )
            })

    # STEP 6: Compare village

    identity_village = get_field(identity, ["village"])
    land_village = get_field(land, ["village"])
    registration_village = get_field(registration, ["village"])

    village_documents = {
        "land_record": land_village,
        "farmer_registration": registration_village
    }

    for document_name, submitted_village in village_documents.items():

        if not identity_village or not submitted_village:

            checks.append({
                "check": f"village_comparison_{document_name}",
                "result": "NOT_AVAILABLE"
            })

            continue

        if clean_value(identity_village) != clean_value(
            submitted_village
        ):

            checks.append({
                "check": f"village_comparison_{document_name}",
                "result": "MISMATCH"
            })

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

    # STEP 7: Compare land area

    land_area = get_field(land, ["land_area"])
    registration_area = get_field(registration, ["land_area"])

    if land_area and registration_area:

        if clean_value(land_area) != clean_value(registration_area):

            checks.append({
                "check": "land_area_comparison",
                "result": "MISMATCH"
            })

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

    else:

        checks.append({
            "check": "land_area_comparison",
            "result": "NOT_AVAILABLE"
        })

    # STEP 8: Overall status

    if missing_documents:
        overall_status = "INCOMPLETE"

    elif issues:
        overall_status = "REVIEW_REQUIRED"

    else:
        overall_status = "CONSISTENCY_CHECK_PASSED"

    # STEP 9: Final report

    report = {
        "project": "SarkarSetu AI",
        "overall_status": overall_status,
        "documents_processed": len(results),
        "missing_documents": missing_documents,
        "checks": checks,
        "issues": issues,
        "human_review_required": (
            overall_status != "CONSISTENCY_CHECK_PASSED"
        )
    }

    return report


# TESTING

if __name__ == "__main__":

    report = verify_documents()

    print("\n========== SARKARSETU AI REPORT ==========")

    print("Overall Status:", report["overall_status"])
    print("Documents Processed:", report["documents_processed"])
    print("Missing Documents:", report["missing_documents"])

    print("\nCHECK RESULTS:")

    for check in report["checks"]:
        print(check)

    print("\nISSUES FOUND:")

    for issue in report["issues"]:
        print(issue)

    print("\nHuman Review Required:",
          report["human_review_required"])

    print("==========================================")