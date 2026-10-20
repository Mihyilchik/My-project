document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".date-field").forEach(el => {
        const rawDate = el.textContent.trim();
        if (rawDate) {
            el.textContent = new Date(rawDate).toLocaleString();
        }
    });
});
