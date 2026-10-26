document.addEventListener("DOMContentLoaded", () => {
    const fileInput = document.getElementById("resume-input");
    const fileNameDisplay = document.getElementById("file-name");
    const form = document.getElementById("tailor-form");
    const jdInput = document.getElementById("jd-input");
    const submitBtn = document.getElementById("submit-btn");
    const btnText = submitBtn.querySelector(".btn-text");
    const spinner = document.getElementById("spinner");

    const emptyState = document.getElementById("empty-state");
    const resultsContent = document.getElementById("results-content");
    const scoreValue = document.getElementById("score-value");
    const matchedTags = document.getElementById("matched-tags");
    const missingTags = document.getElementById("missing-tags");
    const bulletsList = document.getElementById("bullets-list");
    const notesList = document.getElementById("notes-list");

    // Show selected file name
    fileInput.addEventListener("change", (e) => {
        if (e.target.files.length > 0) {
            fileNameDisplay.textContent = `Selected: ${e.target.files[0].name}`;
            fileNameDisplay.style.color = "#0f172a";
            fileNameDisplay.style.fontWeight = "500";
        }
    });

    // Handle Form Submit
    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        if (!fileInput.files[0]) {
            alert("Please upload a PDF resume.");
            return;
        }

        const formData = new FormData();
        formData.append("resume", fileInput.files[0]);
        formData.append("job_description", jdInput.value.trim());

        // UI Loading state
        btnText.textContent = "Analyzing...";
        spinner.classList.remove("hidden");
        submitBtn.disabled = true;

        try {
            const response = await fetch("/api/v1/tailor", {
                method: "POST",
                body: formData,
            });

            if (!response.ok) {
                const err = await response.json();
                throw new Error(err.detail || "Analysis request failed.");
            }

            const data = await response.json();
            renderResults(data);
        } catch (err) {
            alert(`Error: ${err.message}`);
        } finally {
            btnText.textContent = "Analyze & Optimize";
            spinner.classList.add("hidden");
            submitBtn.disabled = false;
        }
    });

    function renderResults(data) {
        // Hide empty state, show results
        emptyState.classList.add("hidden");
        resultsContent.classList.remove("hidden");

        // Score
        scoreValue.textContent = data.match_score;

        // Matched skills
        matchedTags.innerHTML = "";
        (data.matching_skills || []).forEach((skill) => {
            const tag = document.createElement("span");
            tag.className = "tag";
            tag.textContent = skill;
            matchedTags.appendChild(tag);
        });

        // Missing skills
        missingTags.innerHTML = "";
        (data.missing_skills || []).forEach((skill) => {
            const tag = document.createElement("span");
            tag.className = "tag";
            tag.textContent = skill;
            missingTags.appendChild(tag);
        });

        // Rewritten bullets
        bulletsList.innerHTML = "";
        (data.tailored_bullets || []).forEach((item) => {
            const bulletDiv = document.createElement("div");
            bulletDiv.className = "bullet-item";
            bulletDiv.innerHTML = `
        <div class="rewritten">${item.rewritten}</div>
        <div class="original">${item.original}</div>
        <div class="reasoning">💡 ${item.reasoning}</div>
      `;
            bulletsList.appendChild(bulletDiv);
        });

        // Notes
        notesList.innerHTML = "";
        (data.recruiter_notes || []).forEach((note) => {
            const li = document.createElement("li");
            li.textContent = note;
            notesList.appendChild(li);
        });
    }
});