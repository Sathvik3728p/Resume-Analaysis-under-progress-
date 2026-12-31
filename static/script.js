const resumeFile = document.getElementById("resumeFile");
const uploadForm = document.getElementById("uploadForm");
const overlay = document.getElementById("processingOverlay");

resumeFile.addEventListener("change", function () {
    if (this.files.length > 0) {
        overlay.hidden = false;
        uploadForm.submit();
    }
});

window.addEventListener("pageshow", () => {
    overlay.hidden = true;
    uploadForm.reset();
});