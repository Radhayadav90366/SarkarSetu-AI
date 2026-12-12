
from pathlib import Path
from datetime import datetime, timezone
import json

from verification_engine import verify_documents
from ai_explanation import generate_explanation


BASE_DIR = Path(__file__).resolve().parent.parent

RESULT_FOLDER = BASE_DIR / "test_results"
RESULT_FOLDER.mkdir(exist_ok=True)


def run_ai_verification(document_paths, application_id):

    # 1. Run document verification
    report = verify_documents(document_paths)

    # 2. Generate citizen-friendly explanation
    explanation = generate_explanation(report)

    # 3. Combine both results
    final_result = {
        "application_id": application_id,
        "verification_report": report,
        "citizen_explanation": explanation
    }

    # 4. Save the result
    output_file = (
        RESULT_FOLDER / f"{application_id}_report.json"
    )

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            final_result,
            file,
            indent=4,
            ensure_ascii=False
        )

    # 5. Record an audit event without document contents
    audit_event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "application_id": application_id,
        "event": "DOCUMENT_VERIFICATION_COMPLETED",
        "status": report["overall_status"],
        "documents_processed": report["documents_processed"],
        "human_review_required": report["human_review_required"]
    }

    audit_file = RESULT_FOLDER / "audit_log.jsonl"

    with open(audit_file, "a", encoding="utf-8") as file:
        file.write(json.dumps(audit_event) + "\n")

    return final_result


if __name__ == "__main__":

    sample_folder = BASE_DIR / "sample_documents"

    documents = {
        "identity": sample_folder / "identity.png",
        "land_record": sample_folder / "land_record.png",
        "bank_passbook": sample_folder / "bank_passbook.png",
        "farmer_registration": sample_folder / "farmer_registration.png"
    }

    result = run_ai_verification(
        documents,
        "DEMO_APP_001"
    )

    print("\n========== FINAL AI SERVICE ==========")

    print("Application ID:", result["application_id"])

    print(
        "Verification Status:",
        result["verification_report"]["overall_status"]
    )

    print(
        "Human Review:",
        result["verification_report"]["human_review_required"]
    )

    print("\nAI Explanation:")

    print(result["citizen_explanation"]["summary"])

    print("\nFinal AI Service Completed!")