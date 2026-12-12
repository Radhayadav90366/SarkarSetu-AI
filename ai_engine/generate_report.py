
import json
from pathlib import Path
from ai_engine.audit_log import record_audit_event
from ai_engine.verification_engine import verify_documents
from ai_engine.ai_explanation import generate_explanation


BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_FOLDER = BASE_DIR / "test_results"
OUTPUT_FOLDER.mkdir(exist_ok=True)

def generate_final_report(
    document_folder=None,
    application_id="DEMO-APP-001"
    ):
    report = verify_documents(document_folder)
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

    english_explanation = generate_explanation(
        report, language="en"
    )

    hindi_explanation = generate_explanation(
        report, language="hi"
    )

    final_result = {
        "project": "SarkarSetu AI",
        "verification_report": report,
        "explanations": {
            "english": english_explanation,
            "hindi": hindi_explanation
        }
    }

    output_file = (
        OUTPUT_FOLDER / "verification_report.json"
    )

    with open(
        output_file, "w", encoding="utf-8"
    ) as file:

        json.dump(
            final_result,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== FINAL REPORT ==========")

    print(
        "Overall Status:",
        report["overall_status"]
    )

    print(
        "Documents Processed:",
        report["documents_processed"]
    )

    print(
        "Missing Documents:",
        report["missing_documents"]
    )

    print(
        "\nEnglish:",
        english_explanation["summary"]
    )

    print(
        "\nHindi:",
        hindi_explanation["summary"]
    )

    print("\nHuman Review Required:",
          report["human_review_required"])

    print("\nReport saved at:", output_file)

    return final_result


if __name__ == "__main__":
    generate_final_report()