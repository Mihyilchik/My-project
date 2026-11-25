document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.dynamic-gallery').forEach(gallery => {
        const images = JSON.parse(gallery.dataset.images || '[]');
        if (images.length === 0) return;

        let currentIndex = 0;
        const mainImage      = gallery.querySelector('.gallery-main-img');
        const prevBtn        = gallery.querySelector('.gallery-prev');
        const nextBtn        = gallery.querySelector('.gallery-next');
        const thumbs         = gallery.querySelectorAll('.gallery-thumb');
        const currentCounter = gallery.querySelector('.gallery-current');

        function updateGallery() {
            if (mainImage) mainImage.src = images[currentIndex];
            if (currentCounter) currentCounter.textContent = currentIndex + 1;

            thumbs.forEach((thumb, idx) => {
                if (idx === currentIndex) {
                    thumb.classList.add('border-primary');
                    thumb.classList.remove('border-transparent');
                } else {
                    thumb.classList.remove('border-primary');
                    thumb.classList.add('border-transparent');
                }
            });
        }

        if (nextBtn) nextBtn.addEventListener('click', () => {
            currentIndex = (currentIndex + 1) % images.length;
            updateGallery();
        });

        if (prevBtn) prevBtn.addEventListener('click', () => {
            currentIndex = (currentIndex - 1 + images.length) % images.length;
            updateGallery();
        });

        // Клик по любой миниатюре — переход на её индекс
        thumbs.forEach(thumb => {
            thumb.addEventListener('click', () => {
                currentIndex = parseInt(thumb.dataset.index, 10);
                updateGallery();
            });
        });

        // Стрелки клавиатуры
        document.addEventListener('keydown', (e) => {
            if (e.key === 'ArrowRight') {
                currentIndex = (currentIndex + 1) % images.length;
                updateGallery();
            } else if (e.key === 'ArrowLeft') {
                currentIndex = (currentIndex - 1 + images.length) % images.length;
                updateGallery();
            }
        });

        updateGallery(); 
    });
});