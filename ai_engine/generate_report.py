

import json
from pathlib import Path

# Support both direct execution and package execution
try:
    from .audit_log import record_audit_event
    from .verification_engine import verify_documents
    from .ai_explanation import generate_explanation
except ImportError:
    from audit_log import record_audit_event
    from verification_engine import verify_documents
    from ai_explanation import generate_explanation


# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Output directory
OUTPUT_FOLDER = BASE_DIR / "test_results"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


def generate_final_report(
    document_folder=None,
    application_id="DEMO-APP-001"
):
    # Step 1: Verify uploaded documents
    report = verify_documents(document_folder)

    # Step 2: Record audit event
    record_audit_event(
        application_id=application_id,
        event="DOCUMENT_VERIFICATION",
        status=report["overall_status"],
        details={
            "documents_processed": report["documents_processed"],
            "missing_documents": report["missing_documents"],
            "human_review_required": report["human_review_required"]
        }
    )

    # Step 3: Generate English explanation
    english_explanation = generate_explanation(
        report,
        language="en"
    )

    # Step 4: Generate Hindi explanation
    hindi_explanation = generate_explanation(
        report,
        language="hi"
    )

    # Step 5: Prepare final result
    final_result = {
        "project": "SarkarSetu AI",
        "application_id": application_id,
        "verification_report": report,
        "explanations": {
            "english": english_explanation,
            "hindi": hindi_explanation
        }
    }

    # Step 6: Save JSON report
    output_file = OUTPUT_FOLDER / "verification_report.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            final_result,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Step 7: Display final report
    print("\n========== SARKARSETU AI FINAL REPORT ==========")

    print("\nApplication ID:", application_id)

    print("Overall Status:", report["overall_status"])

    print("Documents Processed:", report["documents_processed"])

    print("Missing Documents:", report["missing_documents"])

    print("\nEnglish Explanation:")
    print(english_explanation["summary"])

    print("\nHindi Explanation:")
    print(hindi_explanation["summary"])

    print(
        "\nHuman Review Required:",
        report["human_review_required"]
    )

    print("\nReport saved at:", output_file)

    print("\n========== REPORT GENERATION COMPLETED ==========")

    # Step 8: Return result for dashboard integration
    return final_result


if __name__ == "__main__":
    generate_final_report()
