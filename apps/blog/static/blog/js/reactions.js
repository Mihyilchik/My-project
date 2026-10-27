import { postAction } from "../../../../static/js/utils.js"

const postReactions = document.querySelector("#postReactions")

if (postReactions) {
    const likeBtn = document.querySelector('#likeBtn')
    const dislikeBtn = document.querySelector('#dislikeBtn')
    const likesCount = document.querySelector('#likesCount')
    const dislikesCount = document.querySelector('#dislikesCount')

    async function handleReaction(btn, isLike) {
        const isAuthenticated = postReactions.dataset.isAuthenticated === 'true'
        if (!isAuthenticated) {
            window.location.href = postReactions.dataset.loginUrl
            return;
        }

        const url = btn.dataset.url
        const data = await postAction(url)

        if (data) {
            // Обновляем циферки на экране из ответа сервера
            likesCount.textContent = data.likes_count
            dislikesCount.textContent = data.dislikes_count

            // Переключаем внешний вид кнопки лайка
            if (data.has_liked) {
                likeBtn.className = 'btn btn-success'
            } else {
                likeBtn.className = 'btn btn-light text-muted'
            }

            // Переключаем внешний вид кнопки дизлайка
            if (data.has_disliked) {
                dislikeBtn.className = 'btn btn-danger'
            } else {
                dislikeBtn.className = 'btn btn-light text-muted'
            }
        }
    }

    if (likeBtn) likeBtn.addEventListener('click', () => handleReaction(likeBtn, true))
    if (dislikeBtn) dislikeBtn.addEventListener('click', () => handleReaction(dislikeBtn, false))
}
