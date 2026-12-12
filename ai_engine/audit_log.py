
import json
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

AUDIT_FOLDER = BASE_DIR / "test_results"
AUDIT_FOLDER.mkdir(exist_ok=True)

AUDIT_FILE = AUDIT_FOLDER / "audit_log.jsonl"


def record_audit_event(
    application_id,
    event,
    status,
    details=None
):

    audit_entry = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "application_id": application_id,

        "event": event,

        "status": status,

        "details": details or {}
    }

    with open(
        AUDIT_FILE, "a", encoding="utf-8"
    ) as file:

        file.write(
            json.dumps(
                audit_entry,
                ensure_ascii=False
            ) + "\n"
        )

    return audit_entry


if __name__ == "__main__":

    result = record_audit_event(
        application_id="DEMO-APP-001",
        event="DOCUMENT_VERIFICATION",
        status="REVIEW_REQUIRED",
        details={
            "documents_processed": 4,
            "human_review_required": True
        }
    )

    print("Audit event recorded successfully!")
    print(result)