// reactions.js
import { postAction } from './utils.js';

document.addEventListener('DOMContentLoaded', () => {
    const likeBtn = document.getElementById('likeBtn');
    const dislikeBtn = document.getElementById('dislikeBtn');
    const likesCount = document.getElementById('likesCount');
    const dislikesCount = document.getElementById('dislikesCount');

    if (likeBtn) {
        likeBtn.addEventListener('click', async () => {
            const url = likeBtn.getAttribute('data-url');
            const data = await postAction(url);
            
            if (data) {
                // Обновляем цифры
                likesCount.textContent = data.likes_count;
                dislikesCount.textContent = data.dislikes_count;

                // Меняем стили для Лайка
                if (data.has_liked) {
                    likeBtn.classList.remove('btn-light');
                    likeBtn.classList.add('btn-success', 'text-white', 'border-success');
                } else {
                    likeBtn.classList.remove('btn-success', 'text-white', 'border-success');
                    likeBtn.classList.add('btn-light');
                }

                // Меняем стили для Дизлайка (если он сбросился)
                if (data.has_disliked) {
                    dislikeBtn.classList.remove('btn-light');
                    dislikeBtn.classList.add('btn-danger', 'text-white', 'border-danger');
                } else {
                    dislikeBtn.classList.remove('btn-danger', 'text-white', 'border-danger');
                    dislikeBtn.classList.add('btn-light');
                }
            }
        });
    }

    if (dislikeBtn) {
        dislikeBtn.addEventListener('click', async () => {
            const url = dislikeBtn.getAttribute('data-url');
            const data = await postAction(url);
            
            if (data) {
                likesCount.textContent = data.likes_count;
                dislikesCount.textContent = data.dislikes_count;

                // Меняем стили для Дизлайка
                if (data.has_disliked) {
                    dislikeBtn.classList.remove('btn-light');
                    dislikeBtn.classList.add('btn-danger', 'text-white', 'border-danger');
                } else {
                    dislikeBtn.classList.remove('btn-danger', 'text-white', 'border-danger');
                    dislikeBtn.classList.add('btn-light');
                }

                // Меняем стили для Лайка (если он сбросился)
                if (data.has_liked) {
                    likeBtn.classList.remove('btn-light');
                    likeBtn.classList.add('btn-success', 'text-white', 'border-success');
                } else {
                    likeBtn.classList.remove('btn-success', 'text-white', 'border-success');
                    likeBtn.classList.add('btn-light');
                }
            }
        });
    }
});