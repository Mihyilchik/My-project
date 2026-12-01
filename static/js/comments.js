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

    formatReplyButtons(block) {
        const list = block.querySelector('.replies-list');
        const viewBtn = block.querySelector('.view-replies-btn');
        const controls = block.querySelector('.replies-controls');
        const loadMoreBtn = block.querySelector('.load-more-replies-btn');

        if (!list) return;

        const items = list.querySelectorAll('.reply-item');
        const total = items.length;
        let shown = 0;
        items.forEach(item => { if (item.style.display !== 'none') shown++; });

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

        fetch(url, {
            method: 'POST',
            headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': this.csrfToken }
        })
        .then(response => {
            if (response.status === 401) {
                new bootstrap.Modal(document.getElementById('authModal')).show();
                throw new Error('Unauthorized');
            }
            return response.json();
        })
        .then(data => {
            if (data.status === 'success') {
                const iconSpan = document.getElementById('favorite-post-icon');
                const textSpan = document.getElementById('favorite-post-text');
                
                const heartFill = `<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" class="bi bi-heart-fill" viewBox="0 0 16 16"><path fill-rule="evenodd" d="M8 1.314C12.438-3.248 23.534 4.735 8 15-7.534 4.736 3.562-3.248 8 1.314"/></svg>`;
                const heartOutline = `<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" class="bi bi-heart" viewBox="0 0 16 16"><path d="m8 2.748-.717-.737C5.6.281 2.514.878 1.4 3.053c-.523 1.023-.641 2.5.314 4.385.92 1.815 2.834 3.989 6.286 6.357 3.452-2.368 5.365-4.542 6.286-6.357.955-1.886.838-3.362.314-4.385C13.486.878 10.4.28 8.717 2.01zM8 15C-7.333 4.868 3.279-3.04 7.824 1.143q.09.083.176.171a3 3 0 0 1 .176-.17C12.72-3.042 23.333 4.867 8 15"/></svg>`;

                if (data.is_favorited) {
                    btn.classList.remove('btn-outline-secondary', 'btn-favorite-outline');
                    btn.classList.add('btn-danger');
                    iconSpan.innerHTML = heartFill;
                    textSpan.innerText = 'В избранном';
                } else {
                    btn.classList.remove('btn-danger');
                    btn.classList.add('btn-outline-secondary', 'btn-favorite-outline');
                    iconSpan.innerHTML = heartOutline;
                    textSpan.innerText = 'В избранное';
                }
            }
        })
        .catch(error => { if (error.message !== 'Unauthorized') console.error(error); });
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
        const wrapper = block.querySelector('.replies-wrapper');
        const list = block.querySelector('.replies-list');

        wrapper.classList.remove('d-none');
        viewBtn.classList.add('d-none');

        list.querySelectorAll('.reply-item').forEach((item, idx) => {
            item.style.display = idx < 5 ? '' : 'none';
        });

        this.formatReplyButtons(block);
    }

    handleLoadMoreReplies(loadMoreBtn) {
        const block = document.getElementById(`replies-block-${loadMoreBtn.dataset.commentId}`);
        const list = block.querySelector('.replies-list');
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
        const wrapper = block.querySelector('.replies-wrapper');
        const viewBtn2 = block.querySelector('.view-replies-btn');

        wrapper.classList.add('d-none');
        if (viewBtn2) viewBtn2.classList.remove('d-none');
    }

    handleReplyClick(targetBtn) {
        const commentId = targetBtn.dataset.commentId;
        const container = document.getElementById(`reply-form-container-${commentId}`);
        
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

        container.querySelector('form').addEventListener('submit', (ev) => {
            ev.preventDefault();
            this.submitComment(ev.target, false);
        });
    }

    handleDeleteComment(deleteBtn) {
        if (!confirm('Вы уверены, что хотите удалить этот комментарий? Все ответы на него тоже удалятся.')) return;
        
        const url = deleteBtn.dataset.url;
        
        fetch(url, {
            method: 'POST',
            headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': this.csrfToken }
        })
        .then(r => r.json())
        .then(data => {
            if (data.status === 'success') {
                const commentElement = document.getElementById(`comment-${deleteBtn.dataset.commentId}`);
                const parentBlock = commentElement.closest('.replies-block');
                const replyItem = commentElement.closest('.reply-item');

                if (replyItem) {
                    replyItem.remove(); 
                } else {
                    commentElement.remove(); 
                }

                if (parentBlock) this.formatReplyButtons(parentBlock);
            } else {
                alert(data.message || 'Ошибка при удалении');
            }
        })
        .catch(err => console.error(err));
    }

    handleCancelReply(cancelBtn) {
        const container = cancelBtn.closest('.reply-form-container');
        container.innerHTML = '';
        container.classList.add('d-none');
    }

    submitComment(form, isMainForm) {
        const formData = new FormData(form);
        if (isMainForm) formData.delete('parent');

        fetch(window.location.href, {
            method: 'POST',
            body: formData,
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
        })
        .then(r => r.json())
        .then(data => {
            if (data.status !== 'success') {
                alert('Ошибка: ' + JSON.stringify(data.errors));
                return;
            }

            if (isMainForm) {
                document.querySelector('.comments-list').insertAdjacentHTML('afterbegin', data.html);
                const newCommentBlock = document.querySelector('.comments-list').firstElementChild;
                const repliesBlock = newCommentBlock.querySelector('.replies-block');
                if (repliesBlock) this.formatReplyButtons(repliesBlock);
                
                form.reset();
                return;
            }

            // --- Ответ на комментарий ---
            const parentId = data.parent_id;
            const block = document.getElementById(`replies-block-${parentId}`);
            const wrapper = block.querySelector('.replies-wrapper');
            const list = block.querySelector('.replies-list');
            const viewBtn = block.querySelector('.view-replies-btn');

            const newItem = document.createElement('div');
            newItem.className = 'reply-item';
            newItem.innerHTML = data.html;
            list.appendChild(newItem);

            wrapper.classList.remove('d-none');
            if (viewBtn) viewBtn.classList.add('d-none');
            list.querySelectorAll('.reply-item').forEach(it => { it.style.display = ''; });

            this.formatReplyButtons(block);

            const replyContainer = form.closest('.reply-form-container');
            replyContainer.innerHTML = '';
            replyContainer.classList.add('d-none');
        })
        .catch(err => console.error('Error:', err));
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new CommentManager();

    // Логика кнопки загрузить еще
    let isLoadingComments = false;
    
    document.addEventListener('click', function(e) {
        const btn = e.target.closest('.load-more-btn[data-type="comments"]');
        if (!btn) return;

        e.preventDefault();
        const nextPageUrl = btn.getAttribute('data-next-url');
        if (!nextPageUrl || isLoadingComments) return;

        isLoadingComments = true;
        const originalBtnText = btn.innerHTML;
        
        // Изменение текста кнопки на спиннер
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

            // Если есть следующая то...
            if (data.next_url && data.next_url !== nextPageUrl) {
                btn.setAttribute('data-next-url', data.next_url);
                btn.innerHTML = originalBtnText;
                btn.disabled = false;
            } else {
                btn.remove(); 
            }
        })
        .catch(error => {
            console.error(' Ошибка при загрузке коментариев:', error);
            btn.innerHTML = originalBtnText;
            btn.disabled = false;
        })
        .finally(() => {
            isLoadingComments = false;
        });
    });
});