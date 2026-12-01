document.addEventListener('DOMContentLoaded', function () {
    let isLoading = false;

    function loadMore(element, isButton = false) {
        const nextPageUrl = element.getAttribute('data-next-url');
        const type = element.getAttribute('data-type');

        if (!nextPageUrl || nextPageUrl === '' || isLoading) return;

        isLoading = true;
        console.log(`Загрузка данных для: ${type}, URL: ${nextPageUrl}`);
        
        const spinner = element.querySelector('.spinner-border');
        let originalBtnText = '';
        
        if (isButton) {
            originalBtnText = element.innerHTML;
            element.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span> Загрузка...';
            element.disabled = true;
        } else if (spinner) {
            spinner.style.display = 'inline-block';
        }

        fetch(nextPageUrl, { headers: { 'X-Requested-With': 'XMLHttpRequest' } })
        .then(response => {
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return response.json();
        })
        .then(data => {
            let containerSelector;
            if (type === 'posts' || type === 'fav_posts') {
                containerSelector = '.posts-container';
            } else if (type === 'comments') {
                containerSelector = '.comments-list';
            } else {
                containerSelector = '.products-container';
            }
            
            let targetPaneId = null;
            if (type === 'products') targetPaneId = '#products-content';
            if (type === 'posts') targetPaneId = '#posts-content';
            if (type === 'fav_products') targetPaneId = '#fav-products-content';
            if (type === 'fav_posts') targetPaneId = '#fav-posts-content';
            
            let currentContainer = null;

            if (targetPaneId) {
                const pane = document.querySelector(targetPaneId);
                if (pane) {
                    currentContainer = pane.querySelector(containerSelector);
                }
            }
            
            if (!currentContainer) {
                currentContainer = document.querySelector(containerSelector);
            }

            if (!currentContainer) {
                console.warn('Контейнер для загрузки не найден:', containerSelector);
                if (!isButton) element.remove(); 
                isLoading = false;
                return;
            }

            if (data.html && data.html.trim() !== '') {
                console.log('Вставляем новые элементы в', containerSelector);
                currentContainer.insertAdjacentHTML('beforeend', data.html);
                document.dispatchEvent(new CustomEvent('newContentAdded', { detail: { container: currentContainer } }));
            }

            if (data.next_url && data.next_url !== nextPageUrl) {
                element.setAttribute('data-next-url', data.next_url);
                if (isButton) {
                    element.innerHTML = originalBtnText;
                    element.disabled = false;
                }
            } else {
                console.log('Больше страниц нет');
                element.remove();
            }
            
            isLoading = false;
            if (!isButton && spinner) spinner.style.display = 'none';
            if (!isButton) setTimeout(checkAndLoad, 100);
        })
        .catch(error => {
            console.error(' Ошибка:', error);
            isLoading = false;
            if (isButton) {
                element.innerHTML = originalBtnText;
                element.disabled = false;
            } else if (spinner) {
                spinner.style.display = 'none';
            }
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
            loadMore(loadingBlock, false);
        }
    }

    window.addEventListener('scroll', checkAndLoad);

    // Обработка клика по загрузить еще
    document.addEventListener('click', function(e) {
        const btn = e.target.closest('.load-more-btn');
        if (btn) {
            e.preventDefault(); 
            console.log('Кнопка "Загрузить еще" нажата');
            loadMore(btn, true);
        }
    });

    document.querySelectorAll('button[data-bs-toggle="tab"]').forEach(tab => {
        tab.addEventListener('shown.bs.tab', function () {
            setTimeout(checkAndLoad, 200);
        });
    });

    setTimeout(checkAndLoad, 500);
});