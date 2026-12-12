
from fastapi.responses import FileResponse
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
from uuid import uuid4
from ai_engine.verification_engine import (
    verify_documents,
    REQUIRED_DOCUMENTS
)

from ai_engine.ai_explanation import generate_explanation

app = FastAPI(
    title="SarkarSetu-AI",
    description="AI-powered Digital Governance and Public Services Platform",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5501",
        "http://localhost:5501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Temporary storage
grievances = []
applications = {}

# Upload configuration
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


# -------------------------------
# GRIEVANCE MODULE
# -------------------------------

class Grievance(BaseModel):
    citizen_name: str
    category: str
    description: str
    district: str
    language: str = "English"


@app.get("/")
def home():
    return {
        "message": "Welcome to SarkarSetu-AI!",
        "status": "Backend is running successfully"
    }


@app.post("/grievances")
def register_grievance(grievance: Grievance):
    grievance_id = len(grievances) + 1

    new_grievance = {
        "grievance_id": grievance_id,
        **grievance.model_dump(),
        "status": "Submitted"
    }

    grievances.append(new_grievance)

    return {
        "message": "Grievance registered successfully!",
        "grievance": new_grievance
    }


@app.get("/grievances")
def get_grievances():
    return grievances


# -------------------------------
# FARMER APPLICATION MODULE
# -------------------------------

class FarmerApplication(BaseModel):
    farmer_name: str
    district: str
    village: str
    scheme_name: str
    language: str = "English"


@app.post("/applications")
def register_application(application: FarmerApplication):

    application_id = "SSA-" + str(uuid4())[:8].upper()

    new_application = {
    "application_id": application_id,
    **application.model_dump(),
    "documents": [],
    "verification_status": "Documents Pending",
    "officer_approval": "Pending",
    "rejection_reason": None
}

    applications[application_id] = new_application

    return {
        "message": "Farmer application registered successfully!",
        "application": new_application
    }


# -------------------------------
# DOCUMENT UPLOAD MODULE
# -------------------------------

@app.post("/applications/{application_id}/documents")
async def upload_document(
    application_id: str,
    document_type: str = Form(...),
    file: UploadFile = File(...)
):

    if application_id not in applications:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, JPG, JPEG and PNG files are allowed"
        )

    content = await file.read()

    if len(content) == 0:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size must not exceed 5 MB"
        )

    # Generate a safe unique filename
    saved_filename = f"{uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / saved_filename

    file_path.write_bytes(content)

    document = {
        "document_id": str(uuid4()),
        "document_type": document_type,
        "filename": saved_filename,
        "original_filename": Path(file.filename or "").name,
        "status": "Uploaded"
    }

    applications[application_id]["documents"].append(document)

    applications[application_id]["verification_status"] = (
        "Ready for Verification"
    )

    return {
        "message": "Document uploaded successfully!",
        "document": document,
        "application_id": application_id
    }
# -------------------------------
# VIEW / DOWNLOAD UPLOADED DOCUMENT
# -------------------------------

@app.get("/applications/{application_id}/documents/{document_id}")
def view_document(application_id: str, document_id: str):

    if application_id not in applications:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    application = applications[application_id]

    document = next(
        (
            doc for doc in application["documents"]
            if doc["document_id"] == document_id
        ),
        None
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = UPLOAD_DIR / document["filename"]

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document file not found"
        )

    return FileResponse(
        path=file_path,
        filename=document["original_filename"],
        content_disposition_type="inline"
    )
# ---------------------------------------
# AI DOCUMENT VERIFICATION
# ---------------------------------------

@app.post("/applications/{application_id}/verify")
def verify_application(application_id: str):

    # STEP 1: Check application
    if application_id not in applications:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    application = applications[application_id]

    # STEP 2: Collect uploaded documents
    document_paths = {}

    for document in application["documents"]:

        document_type = document["document_type"]

        if document_type not in REQUIRED_DOCUMENTS:
            continue

        file_path = UPLOAD_DIR / document["filename"]

        if not file_path.is_file():
            continue

        # Current OCR engine supports images, not PDFs
        if file_path.suffix.lower() == ".pdf":
            raise HTTPException(
                status_code=400,
                detail=(
                    "AI verification currently supports JPG, "
                    "JPEG and PNG images. PDF OCR is not "
                    "implemented yet."
                )
            )

        # Use the latest uploaded document of each type
        document_paths[document_type] = file_path

    # STEP 3: Run AI verification
    report = verify_documents(document_paths)

    # STEP 4: Generate citizen-friendly explanation
    explanation = generate_explanation(report)

    # STEP 5: Save verification results
    application["verification_report"] = report

    application["citizen_explanation"] = explanation

    application["verification_status"] = report["overall_status"]

    # STEP 6: Return results
    return {
        "message": "AI document verification completed!",
        "application_id": application_id,
        "verification_report": report,
        "citizen_explanation": explanation,
        "officer_approval": application["officer_approval"]
    }


# -------------------------------
# APPLICATION STATUS
# -------------------------------

@app.get("/applications/{application_id}/status")
def get_application_status(application_id: str):

    if application_id not in applications:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    application = applications[application_id]

    return {
        "application_id": application_id,
        "verification_status": application["verification_status"],
        "officer_approval": application["officer_approval"],
        "rejection_reason": application.get("rejection_reason")
    }


# -------------------------------
# OFFICER APPROVAL MODULE
# -------------------------------

class OfficerDecision(BaseModel):
    decision: str
    reason: str | None = None


@app.put("/applications/{application_id}/decision")
def update_application_decision(
    application_id: str,
    officer_decision: OfficerDecision
):

    if application_id not in applications:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    decision = officer_decision.decision.lower()

    if decision not in ["approved", "rejected"]:
        raise HTTPException(
            status_code=400,
            detail="Decision must be approved or rejected"
        )

    reason = officer_decision.reason

    if decision == "rejected" and (
        not reason or not reason.strip()
    ):
        raise HTTPException(
            status_code=400,
            detail="Rejection reason is required"
        )

    applications[application_id]["officer_approval"] = (
        decision.capitalize()
    )

    if decision == "approved":

        applications[application_id]["verification_status"] = "Verified"

        applications[application_id]["rejection_reason"] = None

    else:

        applications[application_id]["verification_status"] = "Rejected"

        applications[application_id]["rejection_reason"] = reason.strip()

    return {
        "message": f"Application {decision} successfully!",
        "application": applications[application_id]
    }
# VIEW ALL FARMER APPLICATIONS

@app.get("/applications")
def get_applications():
    return list(applications.values())