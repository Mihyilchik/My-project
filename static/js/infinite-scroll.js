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

            console.log("--- СКРОЛЛ СРАБОТАЛ ---");
            console.log("Тип:", type);
            console.log("URL запроса:", nextPageUrl);

            if (!nextPageUrl || nextPageUrl === '') {
                console.log("URL пустой. Удаляем спиннер.");
                loadingBlock.remove();
                return;
            }

            isLoading = true;
            loadingBlock.style.display = 'block';

            fetch(nextPageUrl, {
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            })
            .then(response => {
                console.log("Статус ответа от сервера:", response.status);
                if (!response.ok) throw new Error('Ошибка сервера: ' + response.status);
                return response.json(); 
            })
            .then(data => {
                console.log("Данные от Django:", data);
                
                const containerSelector = type === 'posts' ? '.posts-container' : '.products-container';
                const currentContainer = document.querySelector(containerSelector);

                if (data.html && currentContainer) {
                    currentContainer.insertAdjacentHTML('beforeend', data.html);
                    console.log("Контент успешно вставлен!");
                }

                if (data.next_url) {
                    loadingBlock.setAttribute('data-next-url', data.next_url);
                    loadingBlock.style.display = 'block';
                } else {
                    console.log("Следующей страницы нет. Убираем спиннер.");
                    loadingBlock.remove();
                }
                isLoading = false;
            })
            .catch(error => {
                console.error('🔥 ОШИБКА СКРОЛЛА:', error);
                isLoading = false;
                // УДАЛЯЕМ СПИННЕР, ЧТОБЫ ОН НЕ КРУТИЛСЯ ВЕЧНО
                if (document.body.contains(loadingBlock)) loadingBlock.remove(); 
            });
        }
    });
});