document.addEventListener('DOMContentLoaded', function () {
    let isLoading = false;

    window.addEventListener('scroll', function () {
        if ((window.innerHeight + window.scrollY) >= document.documentElement.scrollHeight - 400) {
            if (isLoading) return;

            const loadingBlocks = Array.from(document.querySelectorAll('.loading')).filter(el => el.offsetParent !== null);
            if (loadingBlocks.length === 0) return;

            const loadingBlock = loadingBlocks[0];
            const nextPageUrl = loadingBlock.getAttribute('data-next-url');
            const type = loadingBlock.getAttribute('data-type');

            if (!nextPageUrl || nextPageUrl === '') {
                loadingBlock.remove();
                return;
            }

            isLoading = true;
            loadingBlock.style.display = 'block';

            fetch(nextPageUrl, {
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            })
            .then(response => {
                if (!response.ok) throw new Error('Ошибка сервера: ' + response.status);
                return response.json(); 
            })
            .then(data => {
                const containerSelector = type === 'posts' ? '.posts-container' : '.products-container';
                const currentContainer = document.querySelector(containerSelector);

                if (data.html && currentContainer) {
                    currentContainer.insertAdjacentHTML('beforeend', data.html);
                    
                    currentContainer.querySelectorAll('.date-field').forEach(el => {
                        if (typeof formatDateElement === 'function') {
                            formatDateElement(el);
                        } else {
                            console.error("Функция formatDateElement не найдена! Проверь format-dates.js");
                        }
                    });
                }

                if (data.next_url) {
                    loadingBlock.setAttribute('data-next-url', data.next_url);
                    loadingBlock.style.display = 'block';
                } else {
                    loadingBlock.remove();
                }
                isLoading = false;
            })
            .catch(error => {
                console.error('🔥 ОШИБКА СКРОЛЛА:', error);
                isLoading = false;
                if (document.body.contains(loadingBlock)) loadingBlock.remove(); 
            });
        }
    });
});