document.addEventListener('DOMContentLoaded', function () {
    let isLoading = false;
    function loadMore(loadingBlock) {
        const nextPageUrl = loadingBlock.getAttribute('data-next-url');
        const type = loadingBlock.getAttribute('data-type');

        if (!nextPageUrl || nextPageUrl === '') {
            loadingBlock.remove();
            updateLoadMoreButton(type, null);
            return;
        }

        isLoading = true;
        const spinner = loadingBlock.querySelector('.spinner-border');
        if (spinner) spinner.style.display = 'inline-block';

        fetch(nextPageUrl, {
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
        })
        .then(response => {
            if (!response.ok) throw new Error('Ошибка сервера: ' + response.status);
            return response.json(); 
        })
        .then(data => {
            const containerSelector = type === 'posts' ? '.posts-container' : 
                                        (type === 'products' ? '.products-container' : 
                                        (type === 'comments' ? '.comments-list' : null));
            const currentContainer = document.querySelector(containerSelector);

            if (data.html && currentContainer) {
                currentContainer.insertAdjacentHTML('beforeend', data.html);
                currentContainer.querySelectorAll('.date-field').forEach(el => {
                    if (typeof formatDateElement === 'function') {
                        formatDateElement(el);
                    }
                });
            }

            if (data.next_url) {
                loadingBlock.setAttribute('data-next-url', data.next_url);
                updateLoadMoreButton(type, data.next_url);
            } else {
                loadingBlock.remove();
                updateLoadMoreButton(type, null);
            }
            isLoading = false;
            if (spinner) spinner.style.display = 'none';
        })
        .catch(error => {
            console.error('🔥 ОШИБКА:', error);
            isLoading = false;
            if (spinner) spinner.style.display = 'none';
        });
    }

    function updateLoadMoreButton(type, nextUrl) {
        const btn = document.querySelector(`.load-more-btn[data-type="${type}"]`);
        if (!btn) return;
        if (nextUrl) {
            btn.setAttribute('data-next-url', nextUrl);
            btn.style.display = '';
        } else {
            btn.style.display = 'none';
        }
    }

    window.addEventListener('scroll', function () {
        if ((window.innerHeight + window.scrollY) >= document.documentElement.scrollHeight - 400) {
            if (isLoading) return;

            const loadingBlocks = Array.from(document.querySelectorAll('.loading')).filter(el => el.offsetParent !== null);
            if (loadingBlocks.length === 0) return;

            const loadingBlock = loadingBlocks[0];
            loadMore(loadingBlock);
        }
    });

    document.addEventListener('click', function(e) {
        const btn = e.target.closest('.load-more-btn');
        if (btn && !isLoading) {
            const type = btn.getAttribute('data-type');
            const nextUrl = btn.getAttribute('data-next-url');
            if (!nextUrl) return;
            let loadingBlock = document.querySelector(`.loading[data-type="${type}"]`);
            if (!loadingBlock) {
                loadingBlock = document.createElement('div');
                loadingBlock.className = 'loading text-center my-4';
                loadingBlock.setAttribute('data-type', type);
                loadingBlock.innerHTML = '<div class="spinner-border text-primary" role="status" style="display: none;"></div>';
                btn.parentNode.insertBefore(loadingBlock, btn.nextSibling);
            }
            loadingBlock.setAttribute('data-next-url', nextUrl);
            loadMore(loadingBlock);
        }
    });
});