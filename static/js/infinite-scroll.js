document.addEventListener('DOMContentLoaded', function () {
    let isLoading = false;

    function loadMore(loadingBlock) {
        const nextPageUrl = loadingBlock.getAttribute('data-next-url');
        const type = loadingBlock.getAttribute('data-type');

        if (!nextPageUrl || nextPageUrl === '' || isLoading) return;

        isLoading = true;
        const spinner = loadingBlock.querySelector('.spinner-border');
        if (spinner) spinner.style.display = 'inline-block';

        fetch(nextPageUrl, { headers: { 'X-Requested-With': 'XMLHttpRequest' } })
        .then(response => {
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return response.json();
        })
        .then(data => {
            // Определяем, какой контейнер искать
            const containerSelector = (type === 'posts' || type === 'fav_posts') ? '.posts-container' : '.products-container';
            
            let targetPaneId = null;
            if (type === 'products') targetPaneId = '#products-content';
            if (type === 'posts') targetPaneId = '#posts-content';
            if (type === 'fav_products') targetPaneId = '#fav-products-content';
            if (type === 'fav_posts') targetPaneId = '#fav-posts-content';
            
            let currentContainer = null;

            // 1. Пытаемся найти контейнер внутри вкладки (для страницы профиля)
            if (targetPaneId) {
                const pane = document.querySelector(targetPaneId);
                if (pane) {
                    currentContainer = pane.querySelector(containerSelector);
                }
            }
            
            // 2. Если не нашли (например, мы на главной странице), ищем просто по классу
            if (!currentContainer) {
                currentContainer = document.querySelector(containerSelector);
            }

            if (data.html && data.html.trim() !== '' && currentContainer) {
                currentContainer.insertAdjacentHTML('beforeend', data.html);
                
                // ВАЖНО: Говорим скрипту дат, что появились новые элементы!
                document.dispatchEvent(new CustomEvent('newContentAdded', { detail: { container: currentContainer } }));
            }

            // Защита от бесконечного цикла
            if (data.next_url && data.next_url !== nextPageUrl) {
                loadingBlock.setAttribute('data-next-url', data.next_url);
            } else {
                loadingBlock.remove();
            }
            
            isLoading = false;
            if (spinner) spinner.style.display = 'none';
            setTimeout(checkAndLoad, 100);
        })
        .catch(error => {
            console.error('🔥 ОШИБКА:', error);
            isLoading = false;
            if (spinner) spinner.style.display = 'none';
            loadingBlock.remove();
        });
    }

    function checkAndLoad() {
        if (isLoading) return;
        const loadingBlocks = Array.from(document.querySelectorAll('.loading')).filter(el => el.offsetParent !== null);
        if (loadingBlocks.length === 0) return;

        const loadingBlock = loadingBlocks[0];
        if (!loadingBlock.getAttribute('data-next-url')) return;

        const rect = loadingBlock.getBoundingClientRect();
        if (rect.top <= window.innerHeight + 400) {
            loadMore(loadingBlock);
        }
    }

    window.addEventListener('scroll', checkAndLoad);

    document.querySelectorAll('button[data-bs-toggle="tab"]').forEach(tab => {
        tab.addEventListener('shown.bs.tab', function () {
            setTimeout(checkAndLoad, 200);
        });
    });

    setTimeout(checkAndLoad, 500);
});