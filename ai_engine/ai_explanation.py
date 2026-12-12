
def generate_explanation(report, language="en"):

    status = report["overall_status"]
    issues = report["issues"]

    if language == "hi":

        if status == "CONSISTENCY_CHECK_PASSED":
            summary = (
                "दस्तावेज़ों की जाँच पूरी हो गई है। "
                "की गई जाँच में कोई असंगति नहीं मिली। "
                "यह दस्तावेज़ों की वास्तविकता या सरकारी "
                "मंज़ूरी का प्रमाण नहीं है।"
            )

        elif status == "INCOMPLETE":
            summary = (
                "कुछ आवश्यक दस्तावेज़ उपलब्ध नहीं हैं। "
                "कृपया आवेदन आगे भेजने से पहले "
                "छूटे हुए दस्तावेज़ जमा करें।"
            )

        else:
            summary = (
                "दस्तावेज़ों की जाँच पूरी हो गई है, "
                "लेकिन कुछ जानकारी की मैन्युअल जाँच "
                "आवश्यक है।"
            )

        issue_messages = []

        for issue in issues:
            issue_type = issue["type"]
            document = issue["document"]

            if issue_type == "MISSING_DOCUMENT":
                message = (
                    f"{document} दस्तावेज़ जमा नहीं किया गया है।"
                )

            elif issue_type == "NAME_REVIEW":
                message = (
                    f"{document} में नाम की वर्तनी या संक्षिप्त "
                    "रूप की जाँच आवश्यक है।"
                )

            elif issue_type == "NAME_MISMATCH":
                message = (
                    f"{document} में दिया गया नाम अन्य "
                    "दस्तावेज़ों के नाम से मेल नहीं खाता।"
                )

            elif issue_type == "VILLAGE_MISMATCH":
                message = (
                    f"{document} में गाँव का विवरण अलग है।"
                )

            elif issue_type == "LAND_AREA_MISMATCH":
                message = (
                    f"{document} में भूमि का क्षेत्रफल "
                    "अलग दिया गया है।"
                )

            else:
                message = (
                    f"{document} दस्तावेज़ की मैन्युअल "
                    "जाँच आवश्यक है।"
                )

            issue_messages.append(message)

        next_step = (
            "अंतिम निर्णय से पहले संबंधित अधिकारी को "
            "चिह्नित जानकारी की जाँच करनी चाहिए।"
        )

    else:

        if status == "CONSISTENCY_CHECK_PASSED":
            summary = (
                "Document checks are complete. No "
                "inconsistencies were detected in the "
                "checks performed. This is not proof of "
                "document authenticity or government approval."
            )

        elif status == "INCOMPLETE":
            summary = (
                "Some required documents are missing. "
                "Please submit the missing documents "
                "before the application proceeds."
            )

        else:
            summary = (
                "Document checks are complete, but "
                "some information requires manual review."
            )

        issue_messages = [
            issue["message"] for issue in issues
        ]

        next_step = (
            "A government officer should review the "
            "flagged information before making a decision."
        )

    return {
        "language": language,
        "status": status,
        "summary": summary,
        "issues_to_review": issue_messages,
        "next_step": next_step
    }


if __name__ == "__main__":

    from .verification_engine import verify_documents

    report = verify_documents()

    english = generate_explanation(report, "en")
    hindi = generate_explanation(report, "hi")

    print("\n========== ENGLISH EXPLANATION ==========")
    print(english["summary"])

    for issue in english["issues_to_review"]:
        print("-", issue)

    print("\nNext Step:", english["next_step"])

    print("\n========== HINDI EXPLANATION ==========")
    print(hindi["summary"])

    for issue in hindi["issues_to_review"]:
        print("-", issue)

    print("\nअगला कदम:", hindi["next_step"])
