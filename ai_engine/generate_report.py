
import json
from pathlib import Path

from verification_engine import verify_documents
from ai_explanation import generate_explanation


BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_FOLDER = BASE_DIR / "test_results"
OUTPUT_FOLDER.mkdir(exist_ok=True)


report = verify_documents()
explanation = generate_explanation(report)

final_result = {
    "verification_report": report,
    "citizen_explanation": explanation
}

output_file = OUTPUT_FOLDER / "verification_report.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(final_result, file, indent=4, ensure_ascii=False)

print("Verification report generated successfully!")
print("Saved at:", output_file)
print("Final Status:", report["overall_status"])