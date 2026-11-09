function formatDateElement(el) {
    const rawDate = el.textContent.trim();
    if (!rawDate) return;

    if (!rawDate.includes('T')) return; 
    
    const dateObj = new Date(rawDate);
    if (!isNaN(dateObj.getTime())) {
        el.textContent = dateObj.toLocaleString('ru-RU', {
            day: '2-digit', month: '2-digit', year: 'numeric',
            hour: '2-digit', minute: '2-digit'
        });
    }
}

document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.date-field').forEach(el => {
        formatDateElement(el);
    });
});