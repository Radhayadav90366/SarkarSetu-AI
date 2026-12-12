
def generate_explanation(report):

    status = report["overall_status"]
    issues = report["issues"]

    if status == "CONSISTENCY_CHECK_PASSED":
        explanation = (
            "The submitted documents were processed. "
            "No inconsistencies were detected in the "
            "checks performed. This is not proof of "
            "document authenticity or official approval."
        )

    elif status == "INCOMPLETE":
        explanation = (
            "Some required documents are missing. "
            "Please submit the missing documents before "
            "the application proceeds to officer review."
        )

    else:
        explanation = (
            "The submitted documents were processed, "
            "but some details need manual verification."
        )

    issue_messages = [
        issue["message"] for issue in issues
    ]

    return {
        "status": status,
        "summary": explanation,
        "issues_to_review": issue_messages,
        "next_step": (
            "A government officer should review the "
            "flagged information before making a decision."
        )
    }


if __name__ == "__main__":

    from .verification_engine import verify_documents

    report = verify_documents()
    explanation = generate_explanation(report)

    print("\n========== CITIZEN-FRIENDLY EXPLANATION ==========")

    print("Status:", explanation["status"])
    print("Summary:", explanation["summary"])

    print("\nDetails to review:")

    for item in explanation["issues_to_review"]:
        print("-", item)

    print("\nNext Step:", explanation["next_step"])

    print("==================================================")