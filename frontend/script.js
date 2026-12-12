const API_URL = "http://127.0.0.1:8001";

// 1. REGISTER GRIEVANCE
document.getElementById("grievanceForm").addEventListener("submit", async function(event) {
    event.preventDefault();

    const data = {
        citizen_name: document.getElementById("citizen_name").value,
        category: document.getElementById("category").value,
        description: document.getElementById("description").value,
        district: document.getElementById("district").value,
        language: document.getElementById("language").value
    };

    try {
        const response = await fetch(`${API_URL}/grievances`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(data)
        });

        const result = await response.json();

        document.getElementById("grievanceMessage").textContent =
            response.ok ? result.message : (result.detail || "Registration failed");

        if (response.ok) this.reset();

    } catch (error) {
        document.getElementById("grievanceMessage").textContent =
            "Cannot connect to backend. Please check the server.";
    }
});


// 2. FARMER APPLICATION
document.getElementById("applicationForm").addEventListener("submit", async function(event) {
    event.preventDefault();

    const data = {
        farmer_name: document.getElementById("farmer_name").value,
        district: document.getElementById("app_district").value,
        village: document.getElementById("village").value,
        scheme_name: document.getElementById("scheme_name").value,
        language: document.getElementById("app_language").value
    };

    try {
        const response = await fetch(`${API_URL}/applications`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(data)
        });

        const result = await response.json();

        document.getElementById("applicationMessage").textContent =
            response.ok
                ? `${result.message} Application ID: ${result.application.application_id}`
                : (result.detail || "Application failed");

        if (response.ok) this.reset();

    } catch (error) {
        document.getElementById("applicationMessage").textContent =
            "Cannot connect to backend. Please check the server.";
    }
});


// 3. DOCUMENT UPLOAD
document.getElementById("uploadForm").addEventListener("submit", async function(event) {
    event.preventDefault();

    const formData = new FormData();

    formData.append("document_type", document.getElementById("document_type").value);
    formData.append("file", document.getElementById("document_file").files[0]);

    const applicationId = document.getElementById("upload_application_id").value;

    try {
        const response = await fetch(
            `${API_URL}/applications/${encodeURIComponent(applicationId)}/documents`,
            {
                method: "POST",
                body: formData
            }
        );

        const result = await response.json();

        document.getElementById("uploadMessage").textContent =
            response.ok ? result.message : (result.detail || "Upload failed");

        if (response.ok) this.reset();

    } catch (error) {
        document.getElementById("uploadMessage").textContent =
            "Cannot connect to backend. Please check the server.";
    }
});


// 4. TRACK APPLICATION STATUS
document.getElementById("trackForm").addEventListener("submit", async function(event) {
    event.preventDefault();

    const applicationId = document.getElementById("track_application_id").value;

    try {
        const response = await fetch(
            `${API_URL}/applications/${encodeURIComponent(applicationId)}/status`
        );

        const result = await response.json();

        document.getElementById("statusMessage").textContent =
            response.ok
                ? `Verification: ${result.verification_status} | Officer Approval: ${result.officer_approval}`
                : (result.detail || "Application not found");

    } catch (error) {
        document.getElementById("statusMessage").textContent =
            "Cannot connect to backend. Please check the server.";
    }
});