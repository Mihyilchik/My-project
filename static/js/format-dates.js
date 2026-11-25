function formatDateElement(el) {
    const rawDate = el.textContent.trim();
    if (!rawDate || !rawDate.includes('T')) return;
    // Убирает лишнее время
    const cleanDate = rawDate.replace(/\.\d+/, '');
    const dateObj = new Date(cleanDate);
    
    if (!isNaN(dateObj.getTime())) {
        el.textContent = dateObj.toLocaleString('ru-RU', {
            day: '2-digit', month: '2-digit', year: 'numeric',
            hour: '2-digit', minute: '2-digit'
        });
    }
}

// Форматирование при 1 загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.date-field').forEach(formatDateElement);
});

// Форматирование дат для постов
document.addEventListener('newContentAdded', (event) => {
    if (event.detail && event.detail.container) {
        event.detail.container.querySelectorAll('.date-field').forEach(formatDateElement);
    }
});