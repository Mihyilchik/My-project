class CommentManager {
    constructor() {
        this.csrfTokenElement = document.querySelector('[name=csrfmiddlewaretoken]');
        this.csrfToken = this.csrfTokenElement ? this.csrfTokenElement.value : '';
        this.init();
    }

    init() {
        document.querySelectorAll('.replies-block').forEach(block => {
            this.formatReplyButtons(block);
        });

        const favoriteBtn = document.getElementById('favorite-post-btn');
        if (favoriteBtn) {
            favoriteBtn.addEventListener('click', (e) => this.handleFavoriteClick(e, favoriteBtn));
        }

        if (!this.csrfTokenElement) return;

        const mainForm = document.getElementById('main-comment-form');
        if (mainForm) {
            mainForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.submitComment(mainForm, true);
            });
        }

        document.body.addEventListener('click', (e) => this.handleDocumentClick(e));
    }

    getReplyWord(n) {
        const mod10 = n % 10;
        const mod100 = n % 100;
        if (mod100 >= 11 && mod100 <= 14) return 'ответов';
        if (mod10 === 1) return 'ответ';
        if (mod10 >= 2 && mod10 <= 4) return 'ответа';
        return 'ответов';
    }

    updateCommentsCounter(list, delta) {
        const counter = document.querySelector('.comments-section h3');
        if (!counter) {
            console.warn('[counter] Не найден .comments-section h3');
            return;
        }

        const m = counter.textContent.match(/\((\d+)\)/);
        if (m) {
            const next = Math.max(0, parseInt(m[1], 10) + delta);
            counter.textContent = counter.textContent.replace(/\(\d+\)/, `(${next})`);
            return;
        }

        if (list) {
            const total = Array.from(list.children).filter(el =>
                el.classList && el.classList.contains('comment-wrapper')
            ).length;
            counter.textContent = `Комментарии (${total})`;
        } else {
            console.warn('[counter] Не удалось обновить счётчик');
        }
    }

    formatReplyButtons(block) {
        if (!block) return;

        const list = block.querySelector('.replies-list');
        const viewBtn = block.querySelector('.view-replies-btn');
        const controls = block.querySelector('.replies-controls');
        const loadMoreBtn = block.querySelector('.load-more-replies-btn');

        if (!list) return;

        const items = list.querySelectorAll('.reply-item');
        const total = items.length;
        let shown = 0;
        items.forEach(item => {
            if (item.style.display !== 'none') shown++;
        });

        if (viewBtn) {
            viewBtn.textContent = `Посмотреть ${total} ${this.getReplyWord(total)}`;
        }

        if (loadMoreBtn) {
            const remaining = total - shown;
            if (remaining > 0) {
                loadMoreBtn.classList.remove('d-none');
                loadMoreBtn.textContent = `Посмотреть ещё ${remaining} ${this.getReplyWord(remaining)}`;
            } else {
                loadMoreBtn.classList.add('d-none');
            }
        }

        if (controls) {
            controls.classList.toggle('d-none', total === 0);
        }
    }

    handleFavoriteClick(e, btn) {
        e.preventDefault();
        const url = btn.getAttribute('data-url');
        if (!url) return;

        fetch(url, {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': this.csrfToken
            }
        })
        .then(response => {
            if (response.status === 401) {
                const modalEl = document.getElementById('authModal');
                if (modalEl && window.bootstrap) {
                    new bootstrap.Modal(modalEl).show();
                }
                throw new Error('Unauthorized');
            }
            return response.json();
        })
        .then(data => {
            if (data.status !== 'success') return;

            const iconSpan = document.getElementById('favorite-post-icon');
            const textSpan = document.getElementById('favorite-post-text');

            const heartFill = `<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" class="bi bi-heart-fill" viewBox="0 0 16 16"><path fill-rule="evenodd" d="M8 1.314C12.438-3.248 23.534 4.735 8 15-7.534 4.736 3.562-3.248 8 1.314"/></svg>`;
            const heartOutline = `<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" class="bi bi-heart" viewBox="0 0 16 16"><path d="m8 2.748-.717-.737C5.6.281 2.514.878 1.4 3.053c-.523 1.023-.641 2.5.314 4.385.92 1.815 2.834 3.989 6.286 6.357 3.452-2.368 5.365-4.542 6.286-6.357.955-1.886.838-3.362.314-4.385C13.486.878 10.4.28 8.717 2.01zM8 15C-7.333 4.868 3.279-3.04 7.824 1.143q.09.083.176.171a3 3 0 0 1 .176-.17C12.72-3.042 23.333 4.867 8 15"/></svg>`;

            if (data.is_favorited) {
                btn.classList.remove('btn-outline-secondary', 'btn-favorite-outline');
                btn.classList.add('btn-danger');
                if (iconSpan) iconSpan.innerHTML = heartFill;
                if (textSpan) textSpan.innerText = 'В избранном';
            } else {
                btn.classList.remove('btn-danger');
                btn.classList.add('btn-outline-secondary', 'btn-favorite-outline');
                if (iconSpan) iconSpan.innerHTML = heartOutline;
                if (textSpan) textSpan.innerText = 'В избранное';
            }
        })
        .catch(error => {
            if (error.message !== 'Unauthorized') console.error(error);
        });
    }

    handleDocumentClick(e) {
        const viewBtn = e.target.closest('.view-replies-btn');
        if (viewBtn) return this.handleViewReplies(viewBtn);

        const loadMoreBtn = e.target.closest('.load-more-replies-btn');
        if (loadMoreBtn) return this.handleLoadMoreReplies(loadMoreBtn);

        const hideBtn = e.target.closest('.hide-replies-btn');
        if (hideBtn) return this.handleHideReplies(hideBtn);

        if (e.target.classList.contains('reply-btn')) {
            return this.handleReplyClick(e.target);
        }

        const deleteBtn = e.target.closest('.delete-comment-btn');
        if (deleteBtn) return this.handleDeleteComment(deleteBtn);

        if (e.target.classList.contains('cancel-reply-btn')) {
            return this.handleCancelReply(e.target);
        }
    }

    handleViewReplies(viewBtn) {
        const block = document.getElementById(`replies-block-${viewBtn.dataset.commentId}`);
        if (!block) return;

        const wrapper = block.querySelector('.replies-wrapper');
        const list = block.querySelector('.replies-list');
        if (!wrapper || !list) return;

        wrapper.classList.remove('d-none');
        viewBtn.classList.add('d-none');

        list.querySelectorAll('.reply-item').forEach((item, idx) => {
            item.style.display = idx < 5 ? '' : 'none';
        });

        this.formatReplyButtons(block);
    }

    handleLoadMoreReplies(loadMoreBtn) {
        const block = document.getElementById(`replies-block-${loadMoreBtn.dataset.commentId}`);
        if (!block) return;

        const list = block.querySelector('.replies-list');
        if (!list) return;

        let added = 0;
        list.querySelectorAll('.reply-item').forEach(item => {
            if (added < 5 && item.style.display === 'none') {
                item.style.display = '';
                added++;
            }
        });

        this.formatReplyButtons(block);
    }

    handleHideReplies(hideBtn) {
        const block = document.getElementById(`replies-block-${hideBtn.dataset.commentId}`);
        if (!block) return;

        const wrapper = block.querySelector('.replies-wrapper');
        const viewBtn2 = block.querySelector('.view-replies-btn');

        if (wrapper) wrapper.classList.add('d-none');
        if (viewBtn2) viewBtn2.classList.remove('d-none');
    }

    handleReplyClick(targetBtn) {
        const commentId = targetBtn.dataset.commentId;
        const container = document.getElementById(`reply-form-container-${commentId}`);
        if (!container) return;

        if (container.innerHTML.trim() !== '') {
            container.classList.toggle('d-none');
            return;
        }

        const formHtml = `
            <form method="post" action="">
                <input type="hidden" name="csrfmiddlewaretoken" value="${this.csrfToken}">
                <input type="hidden" name="parent" value="${commentId}">
                <textarea name="text" class="form-control form-control-sm mb-2" rows="2" placeholder="Напишите ваш ответ..." required></textarea>
                <button type="submit" class="btn btn-sm btn-primary rounded-2">Отправить</button>
                <button type="button" class="btn btn-sm btn-outline-secondary rounded-2 cancel-reply-btn">Отмена</button>
            </form>
        `;
        container.innerHTML = formHtml;
        container.classList.remove('d-none');

        const form = container.querySelector('form');
        if (form) {
            form.addEventListener('submit', (ev) => {
                ev.preventDefault();
                this.submitComment(form, false);
            });
        }
    }

    handleDeleteComment(deleteBtn) {
        if (!confirm('Вы уверены, что хотите удалить этот комментарий? Все ответы на него тоже удалятся.')) return;

        const url = deleteBtn.dataset.url;
        if (!url) return;

        fetch(url, {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': this.csrfToken
            }
        })
        .then(r => r.json())
        .then(data => {
            if (data.status !== 'success') {
                alert(data.message || 'Ошибка при удалении');
                return;
            }

            const commentElement = document.getElementById(`comment-${deleteBtn.dataset.commentId}`);
            if (!commentElement) return;

            const parentBlock = commentElement.closest('.replies-block');
            const replyItem = commentElement.closest('.reply-item');
            const wasRoot = !replyItem; 

            if (replyItem) {
                replyItem.remove();
            } else {
                commentElement.remove();
            }

            if (parentBlock) this.formatReplyButtons(parentBlock);

            if (wasRoot) {
                this.updateCommentsCounter(
                    document.querySelector('.comments-list'),
                    -1
                );
            }
        })
        .catch(err => console.error(err));
    }

    handleCancelReply(cancelBtn) {
        const container = cancelBtn.closest('.reply-form-container');
        if (!container) return;
        container.innerHTML = '';
        container.classList.add('d-none');
    }

    submitComment(form, isMainForm) {
        const formData = new FormData(form);
        if (isMainForm) formData.delete('parent');

        const url = form.getAttribute('action') || window.location.href;

        fetch(url, {
            method: 'POST',
            body: formData,
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
        })
        .then(async (r) => {
            const contentType = r.headers.get('content-type') || '';
            if (!contentType.includes('application/json')) {
                const text = await r.text();
                throw new Error('Сервер вернул не JSON: ' + text.slice(0, 200));
            }
            return r.json();
        })
        .then(data => {
            if (!data || data.status !== 'success') {
                console.error('Comment error:', data);
                const msg = data && data.errors ? JSON.stringify(data.errors) : 'неизвестная ошибка';
                alert('Ошибка при отправке комментария: ' + msg);
                return;
            }

            if (!data.html || !data.html.trim()) {
                console.error('Сервер не вернул HTML комментария');
                alert('Комментарий сохранён, но сервер не вернул HTML. Обновите страницу (F5).');
                return;
            }

            if (isMainForm) {
                const list = document.querySelector('.comments-list');
                if (!list) {
                    console.error('Не найден контейнер .comments-list');
                    return;
                }

                list.insertAdjacentHTML('afterbegin', data.html);

                const placeholder = document.querySelector('.no-comments-placeholder');
                if (placeholder) placeholder.classList.add('d-none');

                this.updateCommentsCounter(list, +1);

                const newCommentBlock = list.firstElementChild;
                if (newCommentBlock) {
                    const repliesBlock = newCommentBlock.querySelector('.replies-block');
                    if (repliesBlock) this.formatReplyButtons(repliesBlock);

                    newCommentBlock.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                    const prevBg = newCommentBlock.style.backgroundColor;
                    newCommentBlock.style.transition = 'background-color 0.6s';
                    newCommentBlock.style.backgroundColor = '#e7f1ff';
                    setTimeout(() => {
                        newCommentBlock.style.backgroundColor = prevBg || '';
                    }, 1200);
                }

                form.reset();
                return;
            }

            const parentId = data.parent_id;
            if (!parentId) {
                console.error('Сервер не вернул parent_id для ответа');
                window.location.reload();
                return;
            }

            const block = document.getElementById(`replies-block-${parentId}`);
            if (!block) {
                console.error('Не найден блок ответов для parent', parentId);
                window.location.reload();
                return;
            }

            const wrapper = block.querySelector('.replies-wrapper');
            const list = block.querySelector('.replies-list');
            const viewBtn = block.querySelector('.view-replies-btn');

            if (!list) {
                console.error('Не найден .replies-list у parent', parentId);
                window.location.reload();
                return;
            }

            const newItem = document.createElement('div');
            newItem.className = 'reply-item';
            newItem.innerHTML = data.html;
            list.appendChild(newItem);

            if (wrapper) wrapper.classList.remove('d-none');
            if (viewBtn) viewBtn.classList.add('d-none');
            list.querySelectorAll('.reply-item').forEach(it => { it.style.display = ''; });

            this.formatReplyButtons(block);

            const replyContainer = form.closest('.reply-form-container');
            if (replyContainer) {
                replyContainer.innerHTML = '';
                replyContainer.classList.add('d-none');
            }
        })
        .catch(err => {
            console.error('Error submitting comment:', err);
            alert('Ошибка при отправке: ' + err.message);
        });
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new CommentManager();

    let isLoadingComments = false;

    document.addEventListener('click', function (e) {
        const btn = e.target.closest('.load-more-btn[data-type="comments"]');
        if (!btn) return;

        e.preventDefault();
        const nextPageUrl = btn.getAttribute('data-next-url');
        if (!nextPageUrl || isLoadingComments) return;

        isLoadingComments = true;
        const originalBtnText = btn.innerHTML;

        btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span> Загрузка...';
        btn.disabled = true;

        fetch(nextPageUrl, { headers: { 'X-Requested-With': 'XMLHttpRequest' } })
        .then(response => {
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return response.json();
        })
        .then(data => {
            const container = document.querySelector('.comments-list');
            if (container && data.html && data.html.trim() !== '') {
                container.insertAdjacentHTML('beforeend', data.html);
            }

            if (data.next_url && data.next_url !== nextPageUrl) {
                btn.setAttribute('data-next-url', data.next_url);
                btn.innerHTML = originalBtnText;
                btn.disabled = false;
            } else {
                btn.remove();
            }
        })
        .catch(error => {
            console.error('Ошибка при загрузке комментариев:', error);
            btn.innerHTML = originalBtnText;
            btn.disabled = false;
        })
        .finally(() => {
            isLoadingComments = false;
        });
    });
});