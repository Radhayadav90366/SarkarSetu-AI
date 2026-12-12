const API_URL = "http://127.0.0.1:8001";

const loadButton = document.getElementById("loadApplications");
const applicationsList = document.getElementById("applicationsList");

// LOAD BUTTON EVENT
loadButton.addEventListener("click", loadApplications);


// =====================================
// LOAD ALL FARMER APPLICATIONS
// =====================================

async function loadApplications() {

    applicationsList.textContent = "Loading applications...";

    try {

        const response = await fetch(`${API_URL}/applications`);

        if (!response.ok) {
            throw new Error("Unable to load applications");
        }

        const applications = await response.json();

        applicationsList.innerHTML = "";

        if (applications.length === 0) {

            applicationsList.textContent = "No applications found.";
            return;

        }

        applications.forEach(application => {

            const card = document.createElement("div");

            card.style.border = "1px solid #ccc";
            card.style.padding = "15px";
            card.style.margin = "15px 0";
            card.style.borderRadius = "8px";


            // FARMER DETAILS

            const details = document.createElement("div");

            const fields = [

                `Application ID: ${application.application_id}`,
                `Farmer: ${application.farmer_name}`,
                `District: ${application.district}`,
                `Village: ${application.village}`,
                `Scheme: ${application.scheme_name}`,
                `Verification: ${application.verification_status}`,
                `Officer Approval: ${application.officer_approval}`,
                `Rejection Reason: ${application.rejection_reason || "None"}`

            ];

            details.textContent = fields.join("\n");
            details.style.whiteSpace = "pre-line";

            card.appendChild(details);


            // =====================================
            // UPLOADED DOCUMENT SECTION
            // =====================================

            const documents = application.documents || [];

            const documentHeading = document.createElement("h3");

            documentHeading.textContent =
                `Uploaded Documents (${documents.length})`;

            card.appendChild(documentHeading);


            if (documents.length === 0) {

                const noDocuments = document.createElement("p");

                noDocuments.textContent = "No documents uploaded.";

                card.appendChild(noDocuments);

            }


            // DISPLAY DOCUMENT NAMES AND VIEW LINKS

            documents.forEach(uploadedDocument => {

                const documentRow = document.createElement("p");

                const documentName =
                    uploadedDocument.original_filename ||
                    uploadedDocument.filename;

                documentRow.textContent =
                    `${uploadedDocument.document_type}: ${documentName} `;


                // VIEW DOCUMENT LINK

                const viewLink = document.createElement("a");

                viewLink.href =
                    `${API_URL}/applications/${encodeURIComponent(application.application_id)}/documents/${encodeURIComponent(uploadedDocument.document_id)}`;

                viewLink.textContent = "View Document";

                viewLink.target = "_blank";

                viewLink.rel = "noopener noreferrer";

                documentRow.appendChild(viewLink);

                card.appendChild(documentRow);

            });


            // =====================================
            // APPROVE BUTTON
            // =====================================

            const approveButton = document.createElement("button");

            approveButton.textContent = "Approve";

            approveButton.disabled =
                application.officer_approval === "Approved";

            approveButton.addEventListener("click", () => {

                updateDecision(
                    application.application_id,
                    "approved"
                );

            });


            // =====================================
            // REJECT BUTTON
            // =====================================

            const rejectButton = document.createElement("button");

            rejectButton.textContent = "Reject";

            rejectButton.style.marginLeft = "10px";

            rejectButton.disabled =
                application.officer_approval === "Rejected";


            rejectButton.addEventListener("click", () => {

                const reason = prompt(
                    "Enter reason for rejecting this application:"
                );

                if (!reason || !reason.trim()) {

                    alert("Rejection reason is required!");

                    return;

                }

                updateDecision(
                    application.application_id,
                    "rejected",
                    reason.trim()
                );

            });


            // ADD BUTTONS TO CARD

            card.appendChild(approveButton);

            card.appendChild(rejectButton);


            // ADD CARD TO DASHBOARD

            applicationsList.appendChild(card);

        });


    } catch (error) {

        console.error("Dashboard Error:", error);

        applicationsList.textContent =
            "Error: " + error.message;

    }

}


// =====================================
// APPROVE OR REJECT APPLICATION
// =====================================

async function updateDecision(applicationId, decision, reason = null) {

    const confirmed = confirm(
        `Are you sure you want to ${decision} this application?`
    );

    if (!confirmed) return;


    try {

        const response = await fetch(

            `${API_URL}/applications/${encodeURIComponent(applicationId)}/decision`,

            {

                method: "PUT",

                headers: {

                    "Content-Type": "application/json"

                },

                body: JSON.stringify({

                    decision: decision,

                    reason: reason

                })

            }

        );


        const result = await response.json();


        if (!response.ok) {

            throw new Error(
                result.detail || "Decision update failed"
            );

        }


        alert(result.message);


        // RELOAD APPLICATIONS AFTER DECISION

        await loadApplications();


    } catch (error) {

        console.error("Decision Error:", error);

        alert(
            error.message || "Unable to update application."
        );

    }

}